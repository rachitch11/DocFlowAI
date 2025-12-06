from datetime import datetime, timedelta
from typing import List

from fastapi import APIRouter, File, UploadFile, HTTPException, Depends
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select

from app.core.config import settings
from app.core.db import get_session
from app.models import Document, User
from app.schemas import DocumentUploadResponse, DocumentRead
from app.services.r2_service import R2Service
from app.api.v1.auth import get_current_user

router = APIRouter()


def _reset_if_new_billing_period(user: User) -> None:
    # Simple monthly reset based on 30 days rolling period
    now = datetime.utcnow()
    if now - user.current_billing_period_start > timedelta(days=30):
        user.current_billing_period_start = now
        user.monthly_docs_used = 0


def _max_docs_for_plan(plan: str) -> int | None:
    if plan == "free":
        return settings.FREE_TIER_MONTHLY_DOCS
    if plan in ("pro", "team"):
        return None  # unlimited for now
    return settings.FREE_TIER_MONTHLY_DOCS


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> DocumentUploadResponse:
    _reset_if_new_billing_period(current_user)
    max_docs = _max_docs_for_plan(current_user.plan)

    if max_docs is not None and current_user.monthly_docs_used >= max_docs:
        raise HTTPException(
            status_code=403,
            detail="Monthly document limit reached for your plan.",
        )

    file_bytes = await file.read()
    r2 = R2Service()
    r2_key = r2.upload_file(
        file_bytes,
        file.content_type or "application/octet-stream",
    )

    doc = Document(
        user_id=current_user.id,
        anonymous_session_id=None,
        original_filename=file.filename,
        r2_key=r2_key,
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(file_bytes),
        processed=False,
    )
    session.add(doc)

    current_user.monthly_docs_used += 1
    session.add(current_user)

    await session.commit()
    await session.refresh(doc)

    remaining = None
    if max_docs is not None:
        remaining = max_docs - current_user.monthly_docs_used

    return DocumentUploadResponse(
        document_id=doc.id,
        status="queued",
        message="Document uploaded successfully.",
        remaining_monthly_docs=remaining,
    )


@router.get("/", response_model=List[DocumentRead])
async def list_documents(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> List[DocumentRead]:
    result = await session.exec(
        select(Document).where(Document.user_id == current_user.id).order_by(
            Document.created_at.desc()
        )
    )
    docs = result.all()
    return [DocumentRead.from_orm(d) for d in docs]

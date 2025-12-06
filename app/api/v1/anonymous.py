from fastapi import APIRouter, File, UploadFile, HTTPException, Depends, Request
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select

from app.core.config import settings
from app.core.db import get_session
from app.models import Document
from app.services.r2_service import R2Service
from app.schemas import DocumentUploadResponse

router = APIRouter()


def get_anonymous_session_id(request: Request) -> str:
    """
    For now, we expect the frontend to send an 'X-Anonymous-Id' header
    or cookie 'anon_id'. You can adjust this to your cookie strategy later.
    """
    anon_id = request.headers.get("X-Anonymous-Id") or request.cookies.get("anon_id")
    if not anon_id:
        raise HTTPException(status_code=400, detail="Missing anonymous session ID")
    return anon_id


@router.post("/upload", response_model=DocumentUploadResponse)
async def anonymous_upload_document(
    request: Request,
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
) -> DocumentUploadResponse:
    anon_id = get_anonymous_session_id(request)

    # Count anonymous docs for this anon_id
    result = await session.exec(
        select(Document).where(Document.anonymous_session_id == anon_id)
    )
    docs = result.all()
    if len(docs) >= settings.ANONYMOUS_MAX_DOCS:
        raise HTTPException(
            status_code=403,
            detail="Anonymous limit reached. Verify your email to unlock 100 docs/month.",
        )

    file_bytes = await file.read()
    r2 = R2Service()
    r2_key = r2.upload_file(
        file_bytes,
        file.content_type or "application/octet-stream",
    )

    doc = Document(
        user_id=None,
        anonymous_session_id=anon_id,
        original_filename=file.filename,
        r2_key=r2_key,
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(file_bytes),
        processed=False,
    )
    session.add(doc)
    await session.commit()
    await session.refresh(doc)

    remaining_uses = max(0, settings.ANONYMOUS_MAX_DOCS - len(docs) - 1)

    return DocumentUploadResponse(
        document_id=doc.id,
        status="queued",
        message="Document uploaded successfully. This counts toward your 3 free uses.",
        remaining_anonymous_uses=remaining_uses,
    )

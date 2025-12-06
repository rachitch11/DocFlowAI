from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.v1.auth import get_current_user
from app.core.db import get_session
from app.models import Document, User

router = APIRouter()


class DealSummary(BaseModel):
    document_id: int
    filename: str
    property_address: str
    deal_type: str  # "lease" | "purchase"
    price: Optional[float] = None
    lease_term_months: Optional[int] = None
    tenant_name: Optional[str] = None
    landlord_name: Optional[str] = None
    key_terms: List[str]


class RealEstateSummaryRequest(BaseModel):
    document_ids: List[int]


async def _get_user_documents_by_ids(
    session: AsyncSession, user: User, document_ids: List[int]
) -> List[Document]:
    if not document_ids:
        return []

    result = await session.exec(
        select(Document).where(
            Document.user_id == user.id,
            Document.id.in_(document_ids),
        )
    )
    docs = result.all()
    found_ids = {d.id for d in docs}
    missing = set(document_ids) - found_ids
    if missing:
        raise HTTPException(
            status_code=404,
            detail=f"Documents not found or not owned by user: {sorted(missing)}",
        )
    return docs


@router.post("/deal-summaries", response_model=List[DealSummary])
async def generate_deal_summaries(
    payload: RealEstateSummaryRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> List[DealSummary]:
    """
    Generate client-ready 'Deal Summary' one-pagers.
    CURRENT VERSION: stub mapping from document IDs.
    LATER: extract address, price, parties from leases/agreements via Groq.
    """
    docs = await _get_user_documents_by_ids(session, current_user, payload.document_ids)

    results: List[DealSummary] = []
    for doc in docs:
        deal_type = "lease" if doc.id % 2 == 0 else "purchase"
        price = float(100000 + (doc.id % 20) * 5000)
        lease_term = 12 if deal_type == "lease" else None

        summary = DealSummary(
            document_id=doc.id,
            filename=doc.original_filename,
            property_address=f"Property #{doc.id}, Example City",
            deal_type=deal_type,
            price=price,
            lease_term_months=lease_term,
            tenant_name="Tenant Inc.",
            landlord_name="Landlord LLC",
            key_terms=[
                "Rent payable monthly in advance.",
                "Security deposit equal to 2 months' rent.",
                "Standard maintenance responsibilities (stub).",
            ],
        )
        results.append(summary)

    return results

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.v1.auth import get_current_user
from app.core.db import get_session
from app.models import Document, User

router = APIRouter()


class VendorSummary(BaseModel):
    vendor_name: str
    total_spent: float
    invoice_count: int


class MonthlyFinancialSummary(BaseModel):
    currency: str = "USD"
    total_spent: float
    total_tax: float
    top_vendors: List[VendorSummary]


class AccountingSummaryRequest(BaseModel):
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


@router.post("/monthly-summary", response_model=MonthlyFinancialSummary)
async def generate_monthly_summary(
    payload: AccountingSummaryRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> MonthlyFinancialSummary:
    """
    Bulk invoice processing → monthly 'Financial Summary Report'.
    CURRENT VERSION: deterministic stub based on document IDs.
    LATER: parse invoices with Groq and compute real values.
    """
    docs = await _get_user_documents_by_ids(session, current_user, payload.document_ids)

    # Stub logic: derive amounts from document IDs so it's deterministic.
    vendor_buckets: dict[str, VendorSummary] = {}
    total_spent = 0.0
    total_tax = 0.0

    for doc in docs:
        vendor_name = f"Vendor-{doc.id % 5 + 1}"
        amount = float(100 + (doc.id % 20) * 10)  # 100–300
        tax = round(amount * 0.18, 2)  # assume 18% stub tax

        total_spent += amount
        total_tax += tax

        if vendor_name not in vendor_buckets:
            vendor_buckets[vendor_name] = VendorSummary(
                vendor_name=vendor_name, total_spent=0.0, invoice_count=0
            )

        vendor_buckets[vendor_name].total_spent += amount
        vendor_buckets[vendor_name].invoice_count += 1

    top_vendors = sorted(
        vendor_buckets.values(), key=lambda v: v.total_spent, reverse=True
    )

    return MonthlyFinancialSummary(
        currency="USD",
        total_spent=round(total_spent, 2),
        total_tax=round(total_tax, 2),
        top_vendors=top_vendors,
    )

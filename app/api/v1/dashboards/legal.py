from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.v1.auth import get_current_user
from app.core.db import get_session
from app.models import Document, User

router = APIRouter()


class RiskyClause(BaseModel):
    type: str  # liability, auto-renewal, termination, jurisdiction
    summary: str


class Obligation(BaseModel):
    party: str
    description: str
    due_date: Optional[str] = None  # ISO date as string for now


class ContractRiskSummary(BaseModel):
    document_id: int
    filename: str
    overall_risk: str  # "low" | "medium" | "high"
    risky_clauses: List[RiskyClause]
    obligations: List[Obligation]
    renewal_date: Optional[str] = None


class LegalSummaryRequest(BaseModel):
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


@router.post("/contract-risks", response_model=List[ContractRiskSummary])
async def analyze_contract_risks(
    payload: LegalSummaryRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> List[ContractRiskSummary]:
    """
    Auto-detect risky clauses + obligations.
    CURRENT VERSION: stub classification based on document IDs.
    LATER: use Groq to detect real clause types.
    """
    docs = await _get_user_documents_by_ids(session, current_user, payload.document_ids)

    results: List[ContractRiskSummary] = []
    for doc in docs:
        # Simple stub risk level
        if doc.id % 3 == 0:
            risk = "high"
        elif doc.id % 3 == 1:
            risk = "medium"
        else:
            risk = "low"

        risky_clauses = [
            RiskyClause(
                type="liability",
                summary="Liability capped at 1x annual fees (stub).",
            ),
            RiskyClause(
                type="auto-renewal",
                summary="Contract auto-renews every 12 months unless terminated 60 days prior (stub).",
            ),
        ]

        obligations = [
            Obligation(
                party="Customer",
                description="Pay invoices within 30 days.",
                due_date=None,
            ),
            Obligation(
                party="Vendor",
                description="Provide 99.5% uptime for hosted services.",
                due_date=None,
            ),
        ]

        results.append(
            ContractRiskSummary(
                document_id=doc.id,
                filename=doc.original_filename,
                overall_risk=risk,
                risky_clauses=risky_clauses,
                obligations=obligations,
                renewal_date=None,
            )
        )

    return results

from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.v1.auth import get_current_user
from app.core.db import get_session
from app.models import Document, User

router = APIRouter()


class CleanClaim(BaseModel):
    document_id: int
    claim_xml: str
    rejection_risk_score: float  # 0–1
    notes: List[str]


class MedicalClaimsRequest(BaseModel):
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


@router.post("/clean-claims", response_model=List[CleanClaim])
async def generate_clean_claims(
    payload: MedicalClaimsRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> List[CleanClaim]:
    """
    CMS-1500 / UB-04 → clean claim XML + rejection risk score.
    CURRENT VERSION: generates stub XML & scores based on doc IDs.
    LATER: parse actual forms and generate real EDI/837 logic.
    """
    docs = await _get_user_documents_by_ids(session, current_user, payload.document_ids)

    results: List[CleanClaim] = []
    for doc in docs:
        risk_score = round(((doc.id % 10) / 10.0), 2)

        xml = f"""
<Claim>
  <DocumentId>{doc.id}</DocumentId>
  <PatientName>Sample Patient</PatientName>
  <ProviderName>Sample Provider</ProviderName>
  <TotalCharge>{100 + (doc.id % 20) * 10}</TotalCharge>
  <DiagnosisCode>R51</DiagnosisCode>
</Claim>
""".strip()

        notes: List[str] = []
        if risk_score > 0.7:
            notes.append("High rejection risk due to incomplete fields (stub).")
        else:
            notes.append("Claim appears structurally valid (stub).")

        results.append(
            CleanClaim(
                document_id=doc.id,
                claim_xml=xml,
                rejection_risk_score=risk_score,
                notes=notes,
            )
        )

    return results

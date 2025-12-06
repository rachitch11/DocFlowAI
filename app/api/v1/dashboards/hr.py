from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.v1.auth import get_current_user
from app.core.db import get_session
from app.models import Document, User
from app.services.report_service import ReportService

router = APIRouter()


class HRBulkRankRequest(BaseModel):
    job_title: Optional[str] = None
    job_description: str
    document_ids: List[int]


class CandidateScore(BaseModel):
    document_id: int
    candidate_name: Optional[str] = None
    score: int  # 0–100
    skills_match: float  # 0–1
    years_experience: float
    expected_salary: Optional[float] = None


class HRBulkRankResponse(BaseModel):
    job_title: Optional[str]
    candidates: List[CandidateScore]
    report_pdf_key: Optional[str] = None
    report_csv_key: Optional[str] = None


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


@router.post("/rank-resumes", response_model=HRBulkRankResponse)
async def rank_resumes(
    payload: HRBulkRankRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> HRBulkRankResponse:
    """
    Bulk resume ranking against a job description.
    CURRENT VERSION: uses simple deterministic scoring (no Groq yet), so it always works.
    LATER: replace scoring logic with real Groq-powered extraction.
    """
    docs = await _get_user_documents_by_ids(session, current_user, payload.document_ids)

    candidates: List[CandidateScore] = []
    for idx, doc in enumerate(docs, start=1):
        # Simple deterministic scoring stub (so it's predictable & testable)
        base_score = 60 + (doc.id % 40)  # 60–99
        skills_match = round(0.6 + (doc.id % 40) / 100, 2)  # 0.6–0.99
        years_experience = float((doc.id % 8) + 1)  # 1–8 years
        expected_salary = float(50000 + (doc.id % 10) * 5000)  # stub salary

        candidates.append(
            CandidateScore(
                document_id=doc.id,
                candidate_name=doc.original_filename.rsplit(".", 1)[0],
                score=int(base_score),
                skills_match=skills_match,
                years_experience=years_experience,
                expected_salary=expected_salary,
            )
        )

    # Sort by score descending, then trim to Top 10 for report
    candidates_sorted = sorted(candidates, key=lambda c: c.score, reverse=True)
    top_10 = candidates_sorted[:10]

    report_service = ReportService()
    report_meta = await report_service.generate_top_candidates_report(
        [c.model_dump() for c in top_10]
    )

    return HRBulkRankResponse(
        job_title=payload.job_title,
        candidates=candidates_sorted,
        report_pdf_key=report_meta.get("pdf_key"),
        report_csv_key=report_meta.get("csv_key"),
    )

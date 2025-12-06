from typing import Any, Dict, List


class ReportService:
    """
    Stub service to generate PDF/CSV reports.
    In production you'll render actual files and store them in R2.
    """

    async def generate_top_candidates_report(
        self, candidates: List[Dict[str, Any]]
    ) -> Dict[str, str]:
        # TODO: implement real PDF/CSV generation
        return {
            "pdf_key": "reports/top_candidates_dummy.pdf",
            "csv_key": "reports/top_candidates_dummy.csv",
        }

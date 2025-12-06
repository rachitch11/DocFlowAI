from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict


class DocumentUploadResponse(BaseModel):
    document_id: int
    status: str
    message: Optional[str] = None
    remaining_anonymous_uses: Optional[int] = None
    remaining_monthly_docs: Optional[int] = None


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    original_filename: str
    document_type: Optional[str]
    processed: bool
    created_at: datetime

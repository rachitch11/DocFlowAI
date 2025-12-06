from datetime import datetime
from typing import Optional

from sqlmodel import SQLModel, Field


class Document(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    user_id: Optional[int] = Field(default=None, foreign_key="user.id", index=True)
    anonymous_session_id: Optional[str] = Field(default=None, index=True)

    original_filename: str
    r2_key: str
    content_type: str
    size_bytes: int

    # generic type label: "resume", "invoice", "contract", etc.
    document_type: Optional[str] = Field(default=None)

    processed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

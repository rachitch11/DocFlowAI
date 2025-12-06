from datetime import datetime
from typing import Optional

from sqlmodel import SQLModel, Field


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)

    # "free" | "pro" | "team"
    plan: str = Field(default="free")

    # Usage tracking
    monthly_docs_used: int = Field(default=0)
    current_billing_period_start: datetime = Field(default_factory=datetime.utcnow)

    is_team_owner: bool = Field(default=False)
    team_id: Optional[int] = Field(default=None, foreign_key="team.id")

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

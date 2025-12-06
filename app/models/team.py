from datetime import datetime
from typing import Optional

from sqlmodel import SQLModel, Field


class Team(SQLModel, table=True):
    """Represents a Team account for the 'Team' plan."""

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(index=True)

    # Optional: owner of the team (user who created it)
    owner_user_id: Optional[int] = Field(default=None, foreign_key="user.id")

    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

from datetime import datetime
from pydantic import BaseModel, EmailStr


class UserRead(BaseModel):
    id: int
    email: EmailStr
    plan: str
    monthly_docs_used: int
    current_billing_period_start: datetime

    class Config:
        orm_mode = True

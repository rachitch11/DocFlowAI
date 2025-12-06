from pydantic import BaseModel, EmailStr


class OTPRequest(BaseModel):
    email: EmailStr


class OTPVerify(BaseModel):
    email: EmailStr
    code: str  # 6-digit code


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"

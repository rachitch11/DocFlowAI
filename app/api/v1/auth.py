from datetime import datetime, timedelta

from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlmodel import select

from app.core.config import settings
from app.core.db import get_session
from app.models import User
from app.schemas import OTPRequest, OTPVerify, TokenPair, UserRead
from app.services.otp_service import OTPService

router = APIRouter()

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")  # not actually used as password flow


def create_access_token(subject: str) -> str:
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode = {"sub": subject, "exp": expire}
    return jwt.encode(to_encode, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def create_refresh_token(subject: str) -> str:
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode = {"sub": subject, "exp": expire}
    return jwt.encode(
        to_encode, settings.JWT_REFRESH_SECRET_KEY, algorithm=settings.JWT_ALGORITHM
    )


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: AsyncSession = Depends(get_session),
) -> User:
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
    )
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    result = await session.exec(select(User).where(User.id == int(user_id)))
    user = result.first()
    if not user:
        raise credentials_exception
    return user


@router.post("/otp/send")
async def send_otp(payload: OTPRequest) -> dict:
    otp_service = OTPService()
    otp_service.generate_and_send(payload.email)
    return {"status": "ok"}


@router.post("/otp/verify", response_model=TokenPair)
async def verify_otp(
    payload: OTPVerify,
    session: AsyncSession = Depends(get_session),
) -> TokenPair:
    otp_service = OTPService()
    if not otp_service.verify(payload.email, payload.code):
        raise HTTPException(status_code=400, detail="Invalid or expired code")

    # Get or create user
    result = await session.exec(select(User).where(User.email == payload.email.lower()))
    user = result.first()
    if not user:
        user = User(email=payload.email.lower())
        session.add(user)
        await session.commit()
        await session.refresh(user)

    access_token = create_access_token(str(user.id))
    refresh_token = create_refresh_token(str(user.id))

    return TokenPair(access_token=access_token, refresh_token=refresh_token)


@router.get("/me", response_model=UserRead)
async def read_me(current_user: User = Depends(get_current_user)) -> UserRead:
    return UserRead.from_orm(current_user)

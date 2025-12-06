from fastapi import APIRouter, Depends

from app.api.v1.auth import get_current_user
from app.models import User
from app.schemas import UserRead

router = APIRouter()


@router.get("/me", response_model=UserRead)
async def read_me(current_user: User = Depends(get_current_user)) -> UserRead:
    return UserRead.from_orm(current_user)

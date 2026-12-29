from datetime import timedelta

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from daurcomm_api.config import get_settings
from daurcomm_api.dependencies import CurrentUser, SessionDep
from daurcomm_api.models import Organization, User
from daurcomm_api.schemas import (
    ChangePasswordRequest,
    LoginRequest,
    TokenResponse,
    UserRead,
)
from daurcomm_api.security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest, session: SessionDep) -> TokenResponse:
    user = await session.scalar(
        select(User)
        .join(Organization, Organization.id == User.organization_id)
        .where(
            Organization.slug == payload.organization_slug,
            User.email == payload.email,
            User.is_active.is_(True),
        )
    )
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email or password is incorrect.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    settings = get_settings()
    return TokenResponse(
        access_token=create_access_token(user.id, user.token_version),
        expires_in=int(timedelta(minutes=settings.access_token_minutes).total_seconds()),
    )


@router.get("/me", response_model=UserRead)
async def get_me(user: CurrentUser) -> UserRead:
    return UserRead.model_validate(user)


@router.post("/change-password", response_model=UserRead)
async def change_password(
    payload: ChangePasswordRequest,
    session: SessionDep,
    user: CurrentUser,
) -> UserRead:
    if not verify_password(payload.current_password, user.password_hash):
        raise HTTPException(status_code=400, detail="The current password is incorrect.")
    if payload.current_password == payload.new_password:
        raise HTTPException(status_code=422, detail="Choose a password you have not used before.")

    user.password_hash = hash_password(payload.new_password)
    user.password_change_required = False
    await session.commit()
    await session.refresh(user)
    return UserRead.model_validate(user)

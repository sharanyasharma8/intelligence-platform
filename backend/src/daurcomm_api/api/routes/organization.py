from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select

from daurcomm_api.dependencies import CurrentUser, SessionDep, require_roles
from daurcomm_api.models import User, UserRole
from daurcomm_api.schemas import UserCreate, UserRead, UserStatusUpdate
from daurcomm_api.security import hash_password

router = APIRouter(prefix="/organization", tags=["organisation"])
ManagerOrAdmin = Annotated[
    User,
    Depends(require_roles(UserRole.ADMIN.value, UserRole.MANAGER.value)),
]
AdminOnly = Annotated[User, Depends(require_roles(UserRole.ADMIN.value))]


@router.get("/users", response_model=list[UserRead])
async def list_users(
    session: SessionDep,
    user: CurrentUser,
    _: ManagerOrAdmin,
) -> list[UserRead]:
    users = await session.scalars(
        select(User)
        .where(User.organization_id == user.organization_id)
        .order_by(User.is_active.desc(), User.full_name)
    )
    return [UserRead.model_validate(item) for item in users]


@router.post("/users", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate,
    session: SessionDep,
    actor: CurrentUser,
    _: AdminOnly,
) -> UserRead:
    existing = await session.scalar(
        select(User).where(
            User.organization_id == actor.organization_id,
            User.email == payload.email,
        )
    )
    if existing is not None:
        raise HTTPException(status_code=409, detail="An employee with this email already exists.")

    new_user = User(
        organization_id=actor.organization_id,
        email=payload.email,
        full_name=payload.full_name.strip(),
        password_hash=hash_password(payload.temporary_password),
        role=payload.role,
        password_change_required=True,
    )
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    return UserRead.model_validate(new_user)


@router.patch("/users/{user_id}/status", response_model=UserRead)
async def update_user_status(
    user_id: UUID,
    payload: UserStatusUpdate,
    session: SessionDep,
    actor: CurrentUser,
    _: AdminOnly,
) -> UserRead:
    target = await session.scalar(
        select(User).where(
            User.id == user_id,
            User.organization_id == actor.organization_id,
        )
    )
    if target is None:
        raise HTTPException(status_code=404, detail="Employee not found.")

    if target.id == actor.id and not payload.is_active:
        raise HTTPException(status_code=403, detail="You cannot deactivate your own account.")

    if target.role == UserRole.ADMIN and target.is_active and not payload.is_active:
        active_admins = await session.scalar(
            select(func.count())
            .select_from(User)
            .where(
                User.organization_id == actor.organization_id,
                User.role == UserRole.ADMIN,
                User.is_active.is_(True),
            )
        )
        if active_admins <= 1:
            raise HTTPException(
                status_code=409,
                detail="The organisation must retain at least one active administrator.",
            )

    if target.is_active != payload.is_active:
        target.token_version += 1
    target.is_active = payload.is_active
    await session.commit()
    await session.refresh(target)
    return UserRead.model_validate(target)

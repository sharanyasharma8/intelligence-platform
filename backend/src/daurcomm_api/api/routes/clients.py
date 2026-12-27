from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from daurcomm_api.dependencies import CurrentUser, SessionDep, require_roles
from daurcomm_api.models import Brand, Campaign, Client, ProjectMember, User, UserRole
from daurcomm_api.schemas import BrandCreate, BrandRead, ClientCreate, ClientRead

router = APIRouter(prefix="/clients", tags=["clients"])
ManagerOrAdmin = Annotated[
    User,
    Depends(require_roles(UserRole.ADMIN.value, UserRole.MANAGER.value)),
]


async def _get_visible_client(session, user: User, client_id: UUID) -> Client:
    query = select(Client).where(
        Client.id == client_id,
        Client.organization_id == user.organization_id,
    )
    if user.role not in {UserRole.ADMIN, UserRole.MANAGER}:
        query = (
            query.join(Campaign, Campaign.client_id == Client.id)
            .join(ProjectMember, ProjectMember.project_id == Campaign.project_id)
            .where(ProjectMember.user_id == user.id)
            .distinct()
        )
    client = await session.scalar(query)
    if client is None:
        raise HTTPException(status_code=404, detail="Client not found.")
    return client


@router.get("", response_model=list[ClientRead])
async def list_clients(session: SessionDep, user: CurrentUser) -> list[ClientRead]:
    query = select(Client).where(Client.organization_id == user.organization_id)
    if user.role not in {UserRole.ADMIN, UserRole.MANAGER}:
        query = (
            query.join(Campaign, Campaign.client_id == Client.id)
            .join(ProjectMember, ProjectMember.project_id == Campaign.project_id)
            .where(ProjectMember.user_id == user.id)
            .distinct()
        )
    clients = await session.scalars(query.order_by(Client.name))
    return [ClientRead.model_validate(client) for client in clients]


@router.post("", response_model=ClientRead, status_code=status.HTTP_201_CREATED)
async def create_client(
    payload: ClientCreate,
    session: SessionDep,
    user: CurrentUser,
    _: ManagerOrAdmin,
) -> ClientRead:
    existing = await session.scalar(
        select(Client.id).where(
            Client.organization_id == user.organization_id,
            Client.name == payload.name,
        )
    )
    if existing is not None:
        raise HTTPException(status_code=409, detail="A client with this name already exists.")

    client = Client(
        organization_id=user.organization_id,
        created_by_id=user.id,
        name=payload.name,
        industry=payload.industry.strip() if payload.industry else None,
        website=payload.website.strip() if payload.website else None,
    )
    session.add(client)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=409,
            detail="A client with this name already exists.",
        ) from None
    await session.refresh(client)
    return ClientRead.model_validate(client)


@router.get("/{client_id}/brands", response_model=list[BrandRead])
async def list_brands(
    client_id: UUID,
    session: SessionDep,
    user: CurrentUser,
) -> list[BrandRead]:
    await _get_visible_client(session, user, client_id)
    brands = await session.scalars(
        select(Brand).where(
            Brand.organization_id == user.organization_id,
            Brand.client_id == client_id,
        ).order_by(Brand.name)
    )
    return [BrandRead.model_validate(brand) for brand in brands]


@router.post(
    "/{client_id}/brands",
    response_model=BrandRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_brand(
    client_id: UUID,
    payload: BrandCreate,
    session: SessionDep,
    user: CurrentUser,
    _: ManagerOrAdmin,
) -> BrandRead:
    client = await session.scalar(
        select(Client).where(
            Client.id == client_id,
            Client.organization_id == user.organization_id,
        )
    )
    if client is None:
        raise HTTPException(status_code=404, detail="Client not found.")
    existing = await session.scalar(
        select(Brand.id).where(Brand.client_id == client_id, Brand.name == payload.name)
    )
    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail="A brand with this name already exists for the client.",
        )

    brand = Brand(
        organization_id=user.organization_id,
        client_id=client_id,
        name=payload.name,
        category=payload.category.strip() if payload.category else None,
        website=payload.website.strip() if payload.website else None,
    )
    session.add(brand)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=409,
            detail="A brand with this name already exists for the client.",
        ) from None
    await session.refresh(brand)
    return BrandRead.model_validate(brand)

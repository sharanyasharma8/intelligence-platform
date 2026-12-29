from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError

from daurcomm_api.dependencies import CurrentUser, SessionDep, require_roles
from daurcomm_api.models import (
    Brand,
    Campaign,
    Client,
    ClientContact,
    CommunicationChannel,
    ProjectMember,
    User,
    UserRole,
)
from daurcomm_api.schemas import (
    BrandCreate,
    BrandRead,
    ClientContactCreate,
    ClientContactRead,
    ClientContactUpdate,
    ClientCreate,
    ClientRead,
)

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


async def _demote_primary_contacts(
    session: SessionDep,
    client_id: UUID,
    organization_id: UUID,
    actor_id: UUID,
    exclude_contact_id: UUID | None = None,
) -> None:
    query = update(ClientContact).where(
        ClientContact.client_id == client_id,
        ClientContact.organization_id == organization_id,
        ClientContact.is_primary.is_(True),
        ClientContact.is_active.is_(True),
    )
    if exclude_contact_id is not None:
        query = query.where(ClientContact.id != exclude_contact_id)
    await session.execute(query.values(is_primary=False, updated_by_id=actor_id))


@router.get("/{client_id}/contacts", response_model=list[ClientContactRead])
async def list_client_contacts(
    client_id: UUID,
    session: SessionDep,
    user: CurrentUser,
    include_inactive: bool = False,
) -> list[ClientContactRead]:
    await _get_visible_client(session, user, client_id)
    if include_inactive and user.role not in {UserRole.ADMIN, UserRole.MANAGER}:
        raise HTTPException(status_code=403, detail="Only managers can view inactive contacts.")

    query = select(ClientContact).where(
        ClientContact.client_id == client_id,
        ClientContact.organization_id == user.organization_id,
    )
    if not include_inactive:
        query = query.where(ClientContact.is_active.is_(True))
    contacts = await session.scalars(
        query.order_by(ClientContact.is_primary.desc(), ClientContact.name.asc())
    )
    return [ClientContactRead.model_validate(contact) for contact in contacts]


@router.post(
    "/{client_id}/contacts",
    response_model=ClientContactRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_client_contact(
    client_id: UUID,
    payload: ClientContactCreate,
    session: SessionDep,
    user: CurrentUser,
    _: ManagerOrAdmin,
) -> ClientContactRead:
    client = await session.scalar(
        select(Client)
        .where(Client.id == client_id, Client.organization_id == user.organization_id)
        .with_for_update()
    )
    if client is None:
        raise HTTPException(status_code=404, detail="Client not found.")

    if payload.is_primary:
        await _demote_primary_contacts(session, client_id, user.organization_id, user.id)

    contact = ClientContact(
        organization_id=user.organization_id,
        client_id=client_id,
        created_by_id=user.id,
        name=payload.name,
        job_title=payload.job_title,
        email=payload.email,
        phone=payload.phone,
        preferred_channel=payload.preferred_channel.value,
        preferred_language=payload.preferred_language,
        notes=payload.notes,
        is_primary=payload.is_primary,
        is_active=True,
    )
    session.add(contact)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=409,
            detail="The contact could not be saved. Check the primary contact selection.",
        ) from None
    await session.refresh(contact)
    return ClientContactRead.model_validate(contact)


@router.patch("/contacts/{contact_id}", response_model=ClientContactRead)
async def update_client_contact(
    contact_id: UUID,
    payload: ClientContactUpdate,
    session: SessionDep,
    user: CurrentUser,
    _: ManagerOrAdmin,
) -> ClientContactRead:
    contact = await session.scalar(
        select(ClientContact).where(
            ClientContact.id == contact_id,
            ClientContact.organization_id == user.organization_id,
        )
    )
    if contact is None:
        raise HTTPException(status_code=404, detail="Contact not found.")

    await session.scalar(
        select(Client)
        .where(
            Client.id == contact.client_id,
            Client.organization_id == user.organization_id,
        )
        .with_for_update()
    )
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="At least one contact field must be provided.")
    if "name" in changes and changes["name"] is None:
        raise HTTPException(status_code=422, detail="Contact name cannot be null.")
    if "preferred_channel" in changes and changes["preferred_channel"] is None:
        raise HTTPException(status_code=422, detail="Preferred channel cannot be null.")
    for flag in ("is_primary", "is_active"):
        if flag in changes and changes[flag] is None:
            raise HTTPException(status_code=422, detail=f"{flag} cannot be null.")

    effective_email = changes.get("email", contact.email)
    effective_phone = changes.get("phone", contact.phone)
    effective_channel = changes.get("preferred_channel", contact.preferred_channel)
    if isinstance(effective_channel, CommunicationChannel):
        effective_channel = effective_channel.value
    if not effective_email and not effective_phone:
        raise HTTPException(
            status_code=422,
            detail="A contact must have an email address or phone number.",
        )
    if effective_channel == CommunicationChannel.EMAIL.value and not effective_email:
        raise HTTPException(
            status_code=422,
            detail="An email address is required for the email preference.",
        )
    if (
        effective_channel in {CommunicationChannel.PHONE.value, CommunicationChannel.WHATSAPP.value}
        and not effective_phone
    ):
        raise HTTPException(
            status_code=422,
            detail="A phone number is required for this preference.",
        )

    if changes.get("is_active") is False:
        changes["is_primary"] = False
    effective_active = changes.get("is_active", contact.is_active)
    effective_primary = changes.get("is_primary", contact.is_primary)
    if effective_primary and not effective_active:
        raise HTTPException(
            status_code=422,
            detail="An inactive contact cannot be the primary contact.",
        )

    if effective_primary:
        await _demote_primary_contacts(
            session,
            contact.client_id,
            user.organization_id,
            user.id,
            exclude_contact_id=contact_id,
        )

    for field, value in changes.items():
        if field == "preferred_channel" and isinstance(value, CommunicationChannel):
            value = value.value
        setattr(contact, field, value)
    contact.updated_by_id = user.id

    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=409,
            detail="The contact could not be updated. Check the primary contact selection.",
        ) from None
    await session.refresh(contact)
    return ClientContactRead.model_validate(contact)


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

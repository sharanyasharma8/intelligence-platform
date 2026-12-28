from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from daurcomm_api.audit import record_activity
from daurcomm_api.dependencies import CurrentUser, SessionDep, require_roles
from daurcomm_api.models import (
    Brand,
    Campaign,
    CampaignCost,
    CampaignStatus,
    Client,
    Project,
    ProjectMember,
    User,
    UserRole,
)
from daurcomm_api.schemas import CampaignCreate, CampaignRead, CampaignUpdate
from daurcomm_api.services import can_manage_project, get_accessible_project

router = APIRouter(prefix="/campaigns", tags=["campaigns"])
ManagerOrAdmin = Annotated[
    User,
    Depends(require_roles(UserRole.ADMIN.value, UserRole.MANAGER.value)),
]


async def _campaign_read(session, campaign: Campaign) -> CampaignRead:
    client = await session.get(Client, campaign.client_id)
    project = await session.get(Project, campaign.project_id)
    brand = await session.get(Brand, campaign.brand_id) if campaign.brand_id else None
    if client is None or project is None:
        raise HTTPException(status_code=404, detail="Campaign context not found.")
    return CampaignRead(
        id=campaign.id,
        client_id=campaign.client_id,
        client_name=client.name,
        brand_id=campaign.brand_id,
        brand_name=brand.name if brand else None,
        project_id=campaign.project_id,
        project_name=project.name,
        name=campaign.name,
        campaign_type=campaign.campaign_type,
        status=campaign.status,
        objective=campaign.objective,
        budget_amount=campaign.budget_amount,
        budget_currency=campaign.budget_currency,
        start_date=campaign.start_date,
        end_date=campaign.end_date,
        created_by_id=campaign.created_by_id,
        created_at=campaign.created_at,
        updated_at=campaign.updated_at,
    )


async def _get_campaign_for_user(
    session,
    user: User,
    campaign_id: UUID,
    *,
    lock: bool = False,
) -> Campaign:
    statement = select(Campaign).where(
        Campaign.id == campaign_id,
        Campaign.organization_id == user.organization_id,
    )
    if lock:
        statement = statement.with_for_update()
    campaign = await session.scalar(statement)
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found.")
    await get_accessible_project(session, user, campaign.project_id)
    return campaign


async def _verify_brand(session, user: User, client_id: UUID, brand_id: UUID | None) -> None:
    if brand_id is None:
        return
    brand = await session.scalar(
        select(Brand).where(
            Brand.id == brand_id,
            Brand.client_id == client_id,
            Brand.organization_id == user.organization_id,
        )
    )
    if brand is None:
        raise HTTPException(
            status_code=422,
            detail="The selected brand does not belong to this client.",
        )


@router.get("", response_model=list[CampaignRead])
async def list_campaigns(session: SessionDep, user: CurrentUser) -> list[CampaignRead]:
    query = (
        select(Campaign)
        .join(Project, Project.id == Campaign.project_id)
        .where(Campaign.organization_id == user.organization_id)
    )
    if user.role != UserRole.ADMIN:
        query = query.join(ProjectMember, ProjectMember.project_id == Campaign.project_id).where(
            ProjectMember.user_id == user.id
        )
    campaigns = await session.scalars(query.order_by(Campaign.updated_at.desc()))
    return [await _campaign_read(session, campaign) for campaign in campaigns]


@router.post("", response_model=CampaignRead, status_code=status.HTTP_201_CREATED)
async def create_campaign(
    payload: CampaignCreate,
    session: SessionDep,
    user: CurrentUser,
    _: ManagerOrAdmin,
) -> CampaignRead:
    client = await session.scalar(
        select(Client).where(
            Client.id == payload.client_id,
            Client.organization_id == user.organization_id,
        )
    )
    if client is None:
        raise HTTPException(status_code=422, detail="The selected client is unavailable.")
    await _verify_brand(session, user, payload.client_id, payload.brand_id)

    project, project_role = await get_accessible_project(session, user, payload.project_id)
    if not can_manage_project(user, project_role):
        raise HTTPException(status_code=403, detail="You cannot create a campaign in this project.")

    campaign = Campaign(
        organization_id=user.organization_id,
        client_id=client.id,
        brand_id=payload.brand_id,
        project_id=project.id,
        created_by_id=user.id,
        name=payload.name,
        campaign_type=payload.campaign_type,
        status=CampaignStatus.DRAFT,
        objective=payload.objective,
        budget_amount=payload.budget_amount,
        budget_currency=payload.budget_currency,
        start_date=payload.start_date,
        end_date=payload.end_date,
    )
    session.add(campaign)
    await session.flush()
    record_activity(
        session,
        organization_id=user.organization_id,
        project_id=project.id,
        actor_id=user.id,
        event_type="campaign.created",
        target_type="campaign",
        target_id=campaign.id,
        summary="Created campaign",
        details={
            "resource_label": campaign.name,
            "campaign_type": campaign.campaign_type.value,
            "status": campaign.status.value,
        },
    )
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=422, detail="Campaign relationships are invalid.") from None
    await session.refresh(campaign)
    return await _campaign_read(session, campaign)


@router.get("/{campaign_id}", response_model=CampaignRead)
async def get_campaign(
    campaign_id: UUID,
    session: SessionDep,
    user: CurrentUser,
) -> CampaignRead:
    campaign = await _get_campaign_for_user(session, user, campaign_id)
    return await _campaign_read(session, campaign)


@router.patch("/{campaign_id}", response_model=CampaignRead)
async def update_campaign(
    campaign_id: UUID,
    payload: CampaignUpdate,
    session: SessionDep,
    user: CurrentUser,
) -> CampaignRead:
    campaign = await _get_campaign_for_user(
        session,
        user,
        campaign_id,
        lock=True,
    )
    _, project_role = await get_accessible_project(session, user, campaign.project_id)
    if not can_manage_project(user, project_role):
        raise HTTPException(status_code=403, detail="You cannot edit this campaign.")

    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="Provide at least one field to update.")
    if "brand_id" in changes:
        await _verify_brand(session, user, campaign.client_id, changes["brand_id"])

    new_budget_amount = changes.get("budget_amount", campaign.budget_amount)
    new_budget_currency = changes.get("budget_currency", campaign.budget_currency)
    if new_budget_amount is not None and new_budget_currency is None:
        raise HTTPException(
            status_code=422,
            detail="A currency is required when a campaign budget is set.",
        )
    if (
        "budget_currency" in changes
        and new_budget_currency != campaign.budget_currency
    ):
        existing_cost = await session.scalar(
            select(CampaignCost.id).where(CampaignCost.campaign_id == campaign.id).limit(1)
        )
        if existing_cost is not None:
            raise HTTPException(
                status_code=409,
                detail="Campaign currency cannot change after cost entries exist.",
            )

    new_start = changes.get("start_date", campaign.start_date)
    new_end = changes.get("end_date", campaign.end_date)
    if new_start and new_end and new_end < new_start:
        raise HTTPException(
            status_code=422,
            detail="Campaign end date cannot be before its start date.",
        )

    actual_changes = {
        field: value
        for field, value in changes.items()
        if getattr(campaign, field) != value
    }
    if not actual_changes:
        return await _campaign_read(session, campaign)

    previous_status = campaign.status
    for field, value in actual_changes.items():
        setattr(campaign, field, value)

    is_status_change = "status" in actual_changes
    record_activity(
        session,
        organization_id=user.organization_id,
        project_id=campaign.project_id,
        actor_id=user.id,
        event_type="campaign.status_changed" if is_status_change else "campaign.updated",
        target_type="campaign",
        target_id=campaign.id,
        summary="Changed campaign status" if is_status_change else "Updated campaign",
        details={
            "resource_label": campaign.name,
            "changed_fields": sorted(actual_changes),
            **(
                {
                    "status_from": previous_status.value,
                    "status_to": campaign.status.value,
                }
                if is_status_change
                else {}
            ),
        },
    )
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(status_code=422, detail="Campaign relationships are invalid.") from None
    await session.refresh(campaign)
    return await _campaign_read(session, campaign)

from decimal import Decimal
from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from daurcomm_api.audit import record_activity
from daurcomm_api.dependencies import CurrentUser, SessionDep
from daurcomm_api.models import Campaign, CampaignCost, CampaignCostType, User
from daurcomm_api.schemas import (
    CampaignCostCreate,
    CampaignCostRead,
    CampaignFinancialSummary,
)
from daurcomm_api.services import can_manage_project, get_accessible_project

router = APIRouter(prefix="/campaigns", tags=["campaign finance"])


async def _campaign_for_user(
    session: AsyncSession,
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


async def _cost_read(
    session: AsyncSession,
    cost: CampaignCost,
) -> CampaignCostRead:
    creator = await session.get(User, cost.created_by_id)
    if creator is None:
        raise HTTPException(status_code=404, detail="Cost record creator not found.")
    return CampaignCostRead(
        id=cost.id,
        campaign_id=cost.campaign_id,
        entry_type=cost.entry_type,
        category=cost.category,
        amount=cost.amount,
        currency=cost.currency,
        description=cost.description,
        source_reference=cost.source_reference,
        incurred_on=cost.incurred_on,
        created_by_id=cost.created_by_id,
        created_by_name=creator.full_name,
        created_at=cost.created_at,
    )


async def _costs_for_campaign(
    session: AsyncSession,
    campaign_id: UUID,
    organization_id: UUID,
) -> list[CampaignCost]:
    result = await session.scalars(
        select(CampaignCost)
        .where(
            CampaignCost.campaign_id == campaign_id,
            CampaignCost.organization_id == organization_id,
        )
        .order_by(CampaignCost.incurred_on.desc(), CampaignCost.created_at.desc())
    )
    return list(result.all())


@router.get(
    "/{campaign_id}/costs",
    response_model=list[CampaignCostRead],
)
async def list_campaign_costs(
    campaign_id: UUID,
    session: SessionDep,
    user: CurrentUser,
) -> list[CampaignCostRead]:
    await _campaign_for_user(session, user, campaign_id)
    costs = await _costs_for_campaign(session, campaign_id, user.organization_id)
    return [await _cost_read(session, item) for item in costs]


@router.post(
    "/{campaign_id}/costs",
    response_model=CampaignCostRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_campaign_cost(
    campaign_id: UUID,
    payload: CampaignCostCreate,
    session: SessionDep,
    user: CurrentUser,
) -> CampaignCostRead:
    campaign = await _campaign_for_user(session, user, campaign_id, lock=True)
    _, project_role = await get_accessible_project(session, user, campaign.project_id)
    if not can_manage_project(user, project_role):
        raise HTTPException(
            status_code=403,
            detail="Only project owners or editors can record campaign costs.",
        )

    if campaign.budget_currency is None:
        campaign.budget_currency = payload.currency
    elif campaign.budget_currency != payload.currency:
        raise HTTPException(
            status_code=422,
            detail=(
                f"This campaign uses {campaign.budget_currency}. "
                "Cost entries must use the same currency."
            ),
        )

    cost = CampaignCost(
        organization_id=user.organization_id,
        campaign_id=campaign.id,
        project_id=campaign.project_id,
        created_by_id=user.id,
        entry_type=payload.entry_type,
        category=payload.category,
        amount=payload.amount,
        currency=payload.currency,
        description=payload.description,
        source_reference=payload.source_reference,
        incurred_on=payload.incurred_on,
    )
    session.add(cost)
    await session.flush()
    record_activity(
        session,
        organization_id=user.organization_id,
        project_id=campaign.project_id,
        actor_id=user.id,
        event_type="campaign.cost_recorded",
        target_type="campaign_cost",
        target_id=cost.id,
        summary=(
            "Recorded campaign cost"
            if payload.entry_type == CampaignCostType.CHARGE
            else "Recorded campaign cost credit"
        ),
        details={
            "resource_label": campaign.name,
            "entry_type": payload.entry_type.value,
            "category": payload.category,
            "amount": str(payload.amount),
            "currency": payload.currency,
            "source_reference": payload.source_reference,
        },
    )
    await session.commit()
    await session.refresh(cost)
    return await _cost_read(session, cost)


@router.get(
    "/{campaign_id}/financial-summary",
    response_model=CampaignFinancialSummary,
)
async def get_campaign_financial_summary(
    campaign_id: UUID,
    session: SessionDep,
    user: CurrentUser,
) -> CampaignFinancialSummary:
    campaign = await _campaign_for_user(session, user, campaign_id)
    costs = await _costs_for_campaign(session, campaign_id, user.organization_id)
    total_charges = sum(
        (item.amount for item in costs if item.entry_type == CampaignCostType.CHARGE),
        Decimal("0.00"),
    )
    total_credits = sum(
        (item.amount for item in costs if item.entry_type == CampaignCostType.CREDIT),
        Decimal("0.00"),
    )
    net_spend = total_charges - total_credits
    remaining_budget = (
        campaign.budget_amount - net_spend
        if campaign.budget_amount is not None
        else None
    )
    return CampaignFinancialSummary(
        campaign_id=campaign.id,
        budget_amount=campaign.budget_amount,
        currency=campaign.budget_currency,
        total_charges=total_charges,
        total_credits=total_credits,
        net_spend=net_spend,
        remaining_budget=remaining_budget,
        entry_count=len(costs),
    )

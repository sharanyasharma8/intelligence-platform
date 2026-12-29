from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from daurcomm_api.audit import record_activity
from daurcomm_api.dependencies import CurrentUser, SessionDep, require_roles
from daurcomm_api.models import (
    Campaign,
    CampaignMetricDefinition,
    CampaignMetricObservation,
    Organization,
    User,
    UserRole,
)
from daurcomm_api.schemas import (
    CampaignMetricDefinitionCreate,
    CampaignMetricDefinitionRead,
    CampaignMetricObservationCreate,
    CampaignMetricObservationRead,
)
from daurcomm_api.services import can_manage_project, get_accessible_project

router = APIRouter(tags=["campaign metrics"])
ManagerOrAdmin = Annotated[
    User,
    Depends(require_roles(UserRole.ADMIN.value, UserRole.MANAGER.value)),
]


async def _campaign_for_user(session, user: User, campaign_id: UUID) -> Campaign:
    campaign = await session.scalar(
        select(Campaign).where(
            Campaign.id == campaign_id,
            Campaign.organization_id == user.organization_id,
        )
    )
    if campaign is None:
        raise HTTPException(status_code=404, detail="Campaign not found.")
    await get_accessible_project(session, user, campaign.project_id)
    return campaign


def _observation_read(
    observation: CampaignMetricObservation,
    definition: CampaignMetricDefinition,
    creator_name: str,
) -> CampaignMetricObservationRead:
    return CampaignMetricObservationRead(
        id=observation.id,
        campaign_id=observation.campaign_id,
        definition=CampaignMetricDefinitionRead.model_validate(definition),
        value=observation.value,
        period_start=observation.period_start,
        period_end=observation.period_end,
        source_name=observation.source_name,
        source_reference=observation.source_reference,
        source_snapshot_on=observation.source_snapshot_on,
        attribution_notes=observation.attribution_notes,
        created_by_id=observation.created_by_id,
        created_by_name=creator_name,
        created_at=observation.created_at,
    )


@router.get(
    "/metric-definitions",
    response_model=list[CampaignMetricDefinitionRead],
)
async def list_metric_definitions(
    session: SessionDep,
    user: CurrentUser,
) -> list[CampaignMetricDefinitionRead]:
    definitions = await session.scalars(
        select(CampaignMetricDefinition)
        .where(CampaignMetricDefinition.organization_id == user.organization_id)
        .order_by(
            CampaignMetricDefinition.code,
            CampaignMetricDefinition.version.desc(),
        )
    )
    return [CampaignMetricDefinitionRead.model_validate(item) for item in definitions]


@router.post(
    "/metric-definitions",
    response_model=CampaignMetricDefinitionRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_metric_definition(
    payload: CampaignMetricDefinitionCreate,
    session: SessionDep,
    user: CurrentUser,
    _: ManagerOrAdmin,
) -> CampaignMetricDefinitionRead:
    organization = await session.scalar(
        select(Organization)
        .where(Organization.id == user.organization_id)
        .with_for_update()
    )
    if organization is None:
        raise HTTPException(status_code=404, detail="Organisation not found.")

    latest_version = await session.scalar(
        select(func.max(CampaignMetricDefinition.version)).where(
            CampaignMetricDefinition.organization_id == user.organization_id,
            CampaignMetricDefinition.code == payload.code,
        )
    )
    definition = CampaignMetricDefinition(
        organization_id=user.organization_id,
        created_by_id=user.id,
        code=payload.code,
        name=payload.name,
        platform=payload.platform,
        unit=payload.unit,
        definition_notes=payload.definition_notes,
        version=(latest_version or 0) + 1,
    )
    session.add(definition)
    try:
        await session.commit()
    except IntegrityError:
        await session.rollback()
        raise HTTPException(
            status_code=409,
            detail="A metric definition version could not be created. Retry the operation.",
        ) from None
    await session.refresh(definition)
    return CampaignMetricDefinitionRead.model_validate(definition)


@router.get(
    "/campaigns/{campaign_id}/metric-observations",
    response_model=list[CampaignMetricObservationRead],
)
async def list_campaign_metric_observations(
    campaign_id: UUID,
    session: SessionDep,
    user: CurrentUser,
) -> list[CampaignMetricObservationRead]:
    await _campaign_for_user(session, user, campaign_id)
    result = await session.execute(
        select(
            CampaignMetricObservation,
            CampaignMetricDefinition,
            User.full_name,
        )
        .join(
            CampaignMetricDefinition,
            CampaignMetricDefinition.id
            == CampaignMetricObservation.metric_definition_id,
        )
        .join(User, User.id == CampaignMetricObservation.created_by_id)
        .where(
            CampaignMetricObservation.campaign_id == campaign_id,
            CampaignMetricObservation.organization_id == user.organization_id,
        )
        .order_by(
            CampaignMetricObservation.period_end.desc(),
            CampaignMetricObservation.created_at.desc(),
        )
    )
    return [
        _observation_read(observation, definition, creator_name)
        for observation, definition, creator_name in result.all()
    ]


@router.post(
    "/campaigns/{campaign_id}/metric-observations",
    response_model=CampaignMetricObservationRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_campaign_metric_observation(
    campaign_id: UUID,
    payload: CampaignMetricObservationCreate,
    session: SessionDep,
    user: CurrentUser,
) -> CampaignMetricObservationRead:
    campaign = await _campaign_for_user(session, user, campaign_id)
    _, project_role = await get_accessible_project(session, user, campaign.project_id)
    if not can_manage_project(user, project_role):
        raise HTTPException(
            status_code=403,
            detail="Only project owners or editors can record campaign metrics.",
        )

    definition = await session.scalar(
        select(CampaignMetricDefinition).where(
            CampaignMetricDefinition.id == payload.metric_definition_id,
            CampaignMetricDefinition.organization_id == user.organization_id,
        )
    )
    if definition is None:
        raise HTTPException(
            status_code=422,
            detail="The selected metric definition is unavailable.",
        )

    observation = CampaignMetricObservation(
        organization_id=user.organization_id,
        campaign_id=campaign.id,
        project_id=campaign.project_id,
        metric_definition_id=definition.id,
        created_by_id=user.id,
        value=payload.value,
        period_start=payload.period_start,
        period_end=payload.period_end,
        source_name=payload.source_name,
        source_reference=payload.source_reference,
        source_snapshot_on=payload.source_snapshot_on,
        attribution_notes=payload.attribution_notes,
    )
    session.add(observation)
    await session.flush()
    record_activity(
        session,
        organization_id=user.organization_id,
        project_id=campaign.project_id,
        actor_id=user.id,
        event_type="campaign.metric_observation_recorded",
        target_type="campaign_metric_observation",
        target_id=observation.id,
        summary="Recorded campaign metric observation",
        details={
            "resource_label": campaign.name,
            "metric_code": definition.code,
            "metric_version": definition.version,
            "metric_name": definition.name,
            "value": str(observation.value),
            "unit": definition.unit,
            "period_start": observation.period_start.isoformat(),
            "period_end": observation.period_end.isoformat(),
            "source_name": observation.source_name,
            "source_reference": observation.source_reference,
        },
    )
    await session.commit()
    await session.refresh(observation)
    return _observation_read(observation, definition, user.full_name)

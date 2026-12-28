from datetime import UTC, datetime
from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from daurcomm_api.audit import record_activity
from daurcomm_api.dependencies import CurrentUser, SessionDep
from daurcomm_api.models import (
    Campaign,
    Deliverable,
    DeliverableReview,
    DeliverableReviewDecision,
    DeliverableStatus,
    ProjectRole,
    User,
)
from daurcomm_api.schemas import (
    DeliverableCreate,
    DeliverableRead,
    DeliverableReviewCreate,
    DeliverableReviewRead,
    DeliverableUpdate,
)
from daurcomm_api.services import can_manage_project, get_accessible_project, verify_project_members

router = APIRouter(tags=["deliverables"])


async def _get_campaign(
    session: AsyncSession,
    user: User,
    campaign_id: UUID,
) -> Campaign:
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


async def _get_deliverable(
    session: AsyncSession,
    user: User,
    deliverable_id: UUID,
) -> tuple[Deliverable, ProjectRole | None]:
    deliverable = await session.scalar(
        select(Deliverable).where(
            Deliverable.id == deliverable_id,
            Deliverable.organization_id == user.organization_id,
        )
    )
    if deliverable is None:
        raise HTTPException(status_code=404, detail="Deliverable not found.")
    _, project_role = await get_accessible_project(session, user, deliverable.project_id)
    return deliverable, project_role


async def _deliverable_read(
    session: AsyncSession,
    deliverable: Deliverable,
) -> DeliverableRead:
    owner = await session.get(User, deliverable.owner_id)
    if owner is None:
        raise HTTPException(status_code=404, detail="Deliverable owner not found.")
    return DeliverableRead(
        id=deliverable.id,
        campaign_id=deliverable.campaign_id,
        project_id=deliverable.project_id,
        owner_id=owner.id,
        owner_name=owner.full_name,
        owner_email=owner.email,
        created_by_id=deliverable.created_by_id,
        title=deliverable.title,
        description=deliverable.description,
        deliverable_type=deliverable.deliverable_type,
        quantity=deliverable.quantity,
        due_date=deliverable.due_date,
        status=deliverable.status,
        submitted_at=deliverable.submitted_at,
        created_at=deliverable.created_at,
        updated_at=deliverable.updated_at,
    )


async def _review_read(
    session: AsyncSession,
    review: DeliverableReview,
) -> DeliverableReviewRead:
    reviewer = await session.get(User, review.reviewer_id)
    if reviewer is None:
        raise HTTPException(status_code=404, detail="Review author not found.")
    return DeliverableReviewRead(
        id=review.id,
        deliverable_id=review.deliverable_id,
        reviewer_id=review.reviewer_id,
        reviewer_name=reviewer.full_name,
        decision=review.decision,
        comment=review.comment,
        created_at=review.created_at,
    )


@router.get(
    "/campaigns/{campaign_id}/deliverables",
    response_model=list[DeliverableRead],
)
async def list_campaign_deliverables(
    campaign_id: UUID,
    session: SessionDep,
    user: CurrentUser,
) -> list[DeliverableRead]:
    await _get_campaign(session, user, campaign_id)
    deliverables = await session.scalars(
        select(Deliverable)
        .where(
            Deliverable.campaign_id == campaign_id,
            Deliverable.organization_id == user.organization_id,
        )
        .order_by(
            Deliverable.due_date.asc().nullslast(),
            Deliverable.created_at.asc(),
        )
    )
    return [await _deliverable_read(session, item) for item in deliverables]


@router.post(
    "/campaigns/{campaign_id}/deliverables",
    response_model=DeliverableRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_campaign_deliverable(
    campaign_id: UUID,
    payload: DeliverableCreate,
    session: SessionDep,
    user: CurrentUser,
) -> DeliverableRead:
    campaign = await _get_campaign(session, user, campaign_id)
    _, project_role = await get_accessible_project(session, user, campaign.project_id)
    if not can_manage_project(user, project_role):
        raise HTTPException(
            status_code=403,
            detail="You cannot manage deliverables in this project.",
        )
    await verify_project_members(session, campaign.project_id, [payload.owner_id])

    deliverable = Deliverable(
        organization_id=user.organization_id,
        campaign_id=campaign.id,
        project_id=campaign.project_id,
        owner_id=payload.owner_id,
        created_by_id=user.id,
        title=payload.title,
        description=payload.description,
        deliverable_type=payload.deliverable_type,
        quantity=payload.quantity,
        due_date=payload.due_date,
        status=DeliverableStatus.PLANNED,
    )
    session.add(deliverable)
    await session.flush()
    record_activity(
        session,
        organization_id=user.organization_id,
        project_id=campaign.project_id,
        actor_id=user.id,
        event_type="deliverable.created",
        target_type="deliverable",
        target_id=deliverable.id,
        summary="Created campaign deliverable",
        details={
            "resource_label": deliverable.title,
            "owner_id": str(deliverable.owner_id),
            "due_date": deliverable.due_date.isoformat() if deliverable.due_date else None,
        },
    )
    await session.commit()
    await session.refresh(deliverable)
    return await _deliverable_read(session, deliverable)


@router.get("/deliverables/{deliverable_id}", response_model=DeliverableRead)
async def get_deliverable(
    deliverable_id: UUID,
    session: SessionDep,
    user: CurrentUser,
) -> DeliverableRead:
    deliverable, _ = await _get_deliverable(session, user, deliverable_id)
    return await _deliverable_read(session, deliverable)


@router.patch("/deliverables/{deliverable_id}", response_model=DeliverableRead)
async def update_deliverable(
    deliverable_id: UUID,
    payload: DeliverableUpdate,
    session: SessionDep,
    user: CurrentUser,
) -> DeliverableRead:
    deliverable, project_role = await _get_deliverable(session, user, deliverable_id)
    if not can_manage_project(user, project_role):
        raise HTTPException(status_code=403, detail="You cannot edit this deliverable.")
    if deliverable.status in {DeliverableStatus.SUBMITTED, DeliverableStatus.APPROVED}:
        raise HTTPException(
            status_code=409,
            detail="Submitted or approved deliverables cannot be edited.",
        )

    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="Provide at least one field to update.")
    if "owner_id" in changes:
        await verify_project_members(
            session,
            deliverable.project_id,
            [changes["owner_id"]],
        )

    actual_changes = {
        field: value
        for field, value in changes.items()
        if getattr(deliverable, field) != value
    }
    if not actual_changes:
        return await _deliverable_read(session, deliverable)

    previous_status = deliverable.status
    owner_changed = "owner_id" in actual_changes
    for field, value in actual_changes.items():
        setattr(deliverable, field, value)
    if owner_changed:
        deliverable.status = DeliverableStatus.PLANNED
        deliverable.submitted_at = None

    record_activity(
        session,
        organization_id=user.organization_id,
        project_id=deliverable.project_id,
        actor_id=user.id,
        event_type="deliverable.updated",
        target_type="deliverable",
        target_id=deliverable.id,
        summary="Updated campaign deliverable",
        details={
            "resource_label": deliverable.title,
            "changed_fields": sorted(actual_changes),
            **(
                {
                    "status_from": previous_status.value,
                    "status_to": deliverable.status.value,
                }
                if owner_changed
                else {}
            ),
        },
    )
    await session.commit()
    await session.refresh(deliverable)
    return await _deliverable_read(session, deliverable)


@router.post("/deliverables/{deliverable_id}/start", response_model=DeliverableRead)
async def start_deliverable_work(
    deliverable_id: UUID,
    session: SessionDep,
    user: CurrentUser,
) -> DeliverableRead:
    deliverable, _ = await _get_deliverable(session, user, deliverable_id)
    if deliverable.owner_id != user.id:
        raise HTTPException(
            status_code=403,
            detail="Only the assigned employee can start this work.",
        )
    if deliverable.status not in {
        DeliverableStatus.PLANNED,
        DeliverableStatus.CHANGES_REQUESTED,
    }:
        raise HTTPException(
            status_code=409,
            detail="This deliverable cannot be started in its current state.",
        )

    deliverable.status = DeliverableStatus.IN_PROGRESS
    record_activity(
        session,
        organization_id=user.organization_id,
        project_id=deliverable.project_id,
        actor_id=user.id,
        event_type="deliverable.started",
        target_type="deliverable",
        target_id=deliverable.id,
        summary="Started campaign deliverable",
        details={"resource_label": deliverable.title},
    )
    await session.commit()
    await session.refresh(deliverable)
    return await _deliverable_read(session, deliverable)


@router.post("/deliverables/{deliverable_id}/submit", response_model=DeliverableRead)
async def submit_deliverable(
    deliverable_id: UUID,
    session: SessionDep,
    user: CurrentUser,
) -> DeliverableRead:
    deliverable, _ = await _get_deliverable(session, user, deliverable_id)
    if deliverable.owner_id != user.id:
        raise HTTPException(
            status_code=403,
            detail="Only the assigned employee can submit this work.",
        )
    if deliverable.status != DeliverableStatus.IN_PROGRESS:
        raise HTTPException(
            status_code=409,
            detail="Start or restart the deliverable before submitting it for review.",
        )

    deliverable.status = DeliverableStatus.SUBMITTED
    deliverable.submitted_at = datetime.now(UTC)
    record_activity(
        session,
        organization_id=user.organization_id,
        project_id=deliverable.project_id,
        actor_id=user.id,
        event_type="deliverable.submitted",
        target_type="deliverable",
        target_id=deliverable.id,
        summary="Submitted deliverable for review",
        details={"resource_label": deliverable.title},
    )
    await session.commit()
    await session.refresh(deliverable)
    return await _deliverable_read(session, deliverable)


@router.get(
    "/deliverables/{deliverable_id}/reviews",
    response_model=list[DeliverableReviewRead],
)
async def list_deliverable_reviews(
    deliverable_id: UUID,
    session: SessionDep,
    user: CurrentUser,
) -> list[DeliverableReviewRead]:
    await _get_deliverable(session, user, deliverable_id)
    reviews = await session.scalars(
        select(DeliverableReview)
        .where(
            DeliverableReview.deliverable_id == deliverable_id,
            DeliverableReview.organization_id == user.organization_id,
        )
        .order_by(DeliverableReview.created_at.asc())
    )
    return [await _review_read(session, item) for item in reviews]


@router.post(
    "/deliverables/{deliverable_id}/reviews",
    response_model=DeliverableReviewRead,
    status_code=status.HTTP_201_CREATED,
)
async def review_deliverable(
    deliverable_id: UUID,
    payload: DeliverableReviewCreate,
    session: SessionDep,
    user: CurrentUser,
) -> DeliverableReviewRead:
    deliverable, project_role = await _get_deliverable(session, user, deliverable_id)
    if not can_manage_project(user, project_role):
        raise HTTPException(
            status_code=403,
            detail="Only project owners or editors can review deliverables.",
        )
    if deliverable.owner_id == user.id:
        raise HTTPException(
            status_code=403,
            detail="Employees cannot approve their own deliverables.",
        )
    if deliverable.status != DeliverableStatus.SUBMITTED:
        raise HTTPException(status_code=409, detail="Only submitted deliverables can be reviewed.")

    review = DeliverableReview(
        organization_id=user.organization_id,
        deliverable_id=deliverable.id,
        reviewer_id=user.id,
        decision=payload.decision,
        comment=payload.comment,
    )
    session.add(review)
    previous_status = deliverable.status
    deliverable.status = (
        DeliverableStatus.APPROVED
        if payload.decision == DeliverableReviewDecision.APPROVED
        else DeliverableStatus.CHANGES_REQUESTED
    )
    record_activity(
        session,
        organization_id=user.organization_id,
        project_id=deliverable.project_id,
        actor_id=user.id,
        event_type="deliverable.reviewed",
        target_type="deliverable",
        target_id=deliverable.id,
        summary=(
            "Approved campaign deliverable"
            if payload.decision == DeliverableReviewDecision.APPROVED
            else "Requested changes to campaign deliverable"
        ),
        details={
            "resource_label": deliverable.title,
            "decision": payload.decision.value,
            "status_from": previous_status.value,
            "status_to": deliverable.status.value,
        },
    )
    await session.commit()
    await session.refresh(review)
    return await _review_read(session, review)

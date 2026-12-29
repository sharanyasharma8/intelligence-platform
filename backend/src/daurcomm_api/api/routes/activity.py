from uuid import UUID

from fastapi import APIRouter, Query
from sqlalchemy import select

from daurcomm_api.dependencies import CurrentUser, SessionDep
from daurcomm_api.models import ActivityEvent, User
from daurcomm_api.schemas import ActivityRead
from daurcomm_api.services import get_accessible_project

router = APIRouter(tags=["activity"])


@router.get("/projects/{project_id}/activity", response_model=list[ActivityRead])
async def list_project_activity(
    project_id: UUID,
    session: SessionDep,
    user: CurrentUser,
    limit: int = Query(default=30, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[ActivityRead]:
    """Return recent activity visible to members of this project."""
    await get_accessible_project(session, user, project_id)

    rows = await session.execute(
        select(ActivityEvent, User.full_name)
        .outerjoin(User, User.id == ActivityEvent.actor_id)
        .where(
            ActivityEvent.organization_id == user.organization_id,
            ActivityEvent.project_id == project_id,
        )
        .order_by(ActivityEvent.created_at.desc(), ActivityEvent.id.desc())
        .limit(limit)
        .offset(offset)
    )
    return [
        ActivityRead(
            id=event.id,
            event_type=event.event_type,
            target_type=event.target_type,
            target_id=event.target_id,
            summary=event.summary,
            details=event.details,
            actor_id=event.actor_id,
            actor_name=actor_name,
            created_at=event.created_at,
        )
        for event, actor_name in rows.all()
    ]

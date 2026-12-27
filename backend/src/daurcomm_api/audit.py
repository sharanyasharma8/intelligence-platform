from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from daurcomm_api.models import ActivityEvent


def record_activity(
    session: AsyncSession,
    *,
    organization_id: UUID,
    project_id: UUID,
    actor_id: UUID,
    event_type: str,
    target_type: str,
    target_id: UUID | None,
    summary: str,
    details: dict[str, Any] | None = None,
) -> None:
    """Stage an activity event in the same transaction as its business change.

    Details should contain small, non-sensitive metadata only. Do not store
    descriptions, email bodies, credentials, document contents or other free text.
    """
    session.add(
        ActivityEvent(
            organization_id=organization_id,
            project_id=project_id,
            actor_id=actor_id,
            event_type=event_type,
            target_type=target_type,
            target_id=target_id,
            summary=summary,
            details=details or {},
            created_at=datetime.now(timezone.utc),
        )
    )

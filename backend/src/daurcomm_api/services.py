from uuid import UUID

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from daurcomm_api.models import (
    Project,
    ProjectMember,
    ProjectRole,
    Task,
    TaskAssignee,
    User,
    UserRole,
)


def forbidden() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="You do not have permission to access this resource.",
    )


async def get_accessible_project(
    session: AsyncSession,
    user: User,
    project_id: UUID,
) -> tuple[Project, ProjectRole | None]:
    project = await session.scalar(
        select(Project).where(
            Project.id == project_id,
            Project.organization_id == user.organization_id,
        )
    )
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")

    if user.role == UserRole.ADMIN:
        return project, ProjectRole.OWNER

    membership = await session.scalar(
        select(ProjectMember).where(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == user.id,
        )
    )
    if membership is None:
        raise HTTPException(status_code=404, detail="Project not found.")
    return project, membership.role


def can_manage_project(user: User, project_role: ProjectRole | None) -> bool:
    return user.role == UserRole.ADMIN or project_role in {ProjectRole.OWNER, ProjectRole.EDITOR}


async def verify_org_users(
    session: AsyncSession,
    organization_id: UUID,
    user_ids: list[UUID],
) -> list[User]:
    if not user_ids:
        return []
    if len(user_ids) != len(set(user_ids)):
        raise HTTPException(status_code=422, detail="Duplicate user IDs are not allowed.")
    users = list(
        (
            await session.scalars(
                select(User).where(
                    User.organization_id == organization_id,
                    User.id.in_(user_ids),
                    User.is_active.is_(True),
                )
            )
        ).all()
    )
    if len(users) != len(user_ids):
        raise HTTPException(status_code=422, detail="One or more users are unavailable.")
    return users


async def verify_project_members(
    session: AsyncSession,
    project_id: UUID,
    user_ids: list[UUID],
) -> None:
    if not user_ids:
        return
    if len(user_ids) != len(set(user_ids)):
        raise HTTPException(status_code=422, detail="Duplicate task assignees are not allowed.")
    members = set(
        (
            await session.scalars(
                select(ProjectMember.user_id)
                .join(User, User.id == ProjectMember.user_id)
                .where(
                    ProjectMember.project_id == project_id,
                    ProjectMember.user_id.in_(user_ids),
                    User.is_active.is_(True),
                )
            )
        ).all()
    )
    if members != set(user_ids):
        raise HTTPException(
            status_code=422,
            detail="Every assignee must be an active member of this project.",
        )


async def get_task_for_user(
    session: AsyncSession,
    user: User,
    task_id: UUID,
) -> tuple[Task, ProjectRole | None]:
    task = await session.scalar(
        select(Task).where(
            Task.id == task_id,
            Task.organization_id == user.organization_id,
        )
    )
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found.")
    _, role = await get_accessible_project(session, user, task.project_id)
    return task, role


async def task_assignee_ids(session: AsyncSession, task_id: UUID) -> list[UUID]:
    return list(
        (
            await session.scalars(
                select(TaskAssignee.user_id).where(TaskAssignee.task_id == task_id)
            )
        ).all()
    )

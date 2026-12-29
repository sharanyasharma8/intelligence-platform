from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from daurcomm_api.audit import record_activity
from daurcomm_api.dependencies import CurrentUser, SessionDep
from daurcomm_api.models import Project, ProjectMember, ProjectRole, User, UserRole
from daurcomm_api.schemas import (
    ProjectCreate,
    ProjectMemberCreate,
    ProjectMemberRead,
    ProjectRead,
    ProjectUpdate,
)
from daurcomm_api.services import can_manage_project, get_accessible_project, verify_org_users

router = APIRouter(prefix="/projects", tags=["projects"])


async def _member_read(session: AsyncSession, membership: ProjectMember) -> ProjectMemberRead:
    member = await session.get(User, membership.user_id)
    if member is None:
        raise HTTPException(status_code=404, detail="Project member not found.")
    return ProjectMemberRead(
        user_id=member.id,
        role=membership.role,
        email=member.email,
        full_name=member.full_name,
        is_active=member.is_active,
    )


@router.get("", response_model=list[ProjectRead])
async def list_projects(session: SessionDep, user: CurrentUser) -> list[ProjectRead]:
    query = select(Project).where(Project.organization_id == user.organization_id)
    if user.role != UserRole.ADMIN:
        query = query.join(ProjectMember).where(ProjectMember.user_id == user.id)
    projects = await session.scalars(query.order_by(Project.updated_at.desc()))
    return [ProjectRead.model_validate(project) for project in projects]


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
async def create_project(
    payload: ProjectCreate,
    session: SessionDep,
    user: CurrentUser,
) -> ProjectRead:
    if user.role not in {UserRole.ADMIN, UserRole.MANAGER}:
        raise HTTPException(status_code=403, detail="Only managers can create projects.")

    project = Project(
        organization_id=user.organization_id,
        owner_id=user.id,
        name=payload.name.strip(),
        description=payload.description,
    )
    session.add(project)
    await session.flush()
    session.add(ProjectMember(project_id=project.id, user_id=user.id, role=ProjectRole.OWNER))
    record_activity(
        session,
        organization_id=user.organization_id,
        project_id=project.id,
        actor_id=user.id,
        event_type="project.created",
        target_type="project",
        target_id=project.id,
        summary="Created the project",
        details={"resource_label": project.name},
    )
    await session.commit()
    await session.refresh(project)
    return ProjectRead.model_validate(project)


@router.get("/{project_id}", response_model=ProjectRead)
async def get_project(project_id: UUID, session: SessionDep, user: CurrentUser) -> ProjectRead:
    project, _ = await get_accessible_project(session, user, project_id)
    return ProjectRead.model_validate(project)


@router.patch("/{project_id}", response_model=ProjectRead)
async def update_project(
    project_id: UUID,
    payload: ProjectUpdate,
    session: SessionDep,
    user: CurrentUser,
) -> ProjectRead:
    project, project_role = await get_accessible_project(session, user, project_id)
    if not can_manage_project(user, project_role):
        raise HTTPException(status_code=403, detail="You cannot edit this project.")

    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="Provide at least one field to update.")

    actual_changes = {}
    for field, value in changes.items():
        if field == "name" and value:
            value = value.strip()
        if getattr(project, field) != value:
            actual_changes[field] = value

    if not actual_changes:
        return ProjectRead.model_validate(project)

    previous_status = project.status
    for field, value in actual_changes.items():
        setattr(project, field, value)

    details = {"changed_fields": sorted(actual_changes), "resource_label": project.name}
    if "status" in actual_changes:
        details["status_from"] = previous_status.value
        details["status_to"] = project.status.value
    record_activity(
        session,
        organization_id=user.organization_id,
        project_id=project.id,
        actor_id=user.id,
        event_type="project.updated",
        target_type="project",
        target_id=project.id,
        summary="Updated project details",
        details=details,
    )
    await session.commit()
    await session.refresh(project)
    return ProjectRead.model_validate(project)


@router.get("/{project_id}/members", response_model=list[ProjectMemberRead])
async def list_project_members(
    project_id: UUID,
    session: SessionDep,
    user: CurrentUser,
) -> list[ProjectMemberRead]:
    await get_accessible_project(session, user, project_id)
    memberships = await session.scalars(
        select(ProjectMember)
        .where(ProjectMember.project_id == project_id)
        .order_by(ProjectMember.added_at)
    )
    return [await _member_read(session, item) for item in memberships]


@router.post(
    "/{project_id}/members",
    response_model=ProjectMemberRead,
    status_code=status.HTTP_201_CREATED,
)
async def add_project_member(
    project_id: UUID,
    payload: ProjectMemberCreate,
    session: SessionDep,
    user: CurrentUser,
) -> ProjectMemberRead:
    _, project_role = await get_accessible_project(session, user, project_id)
    if not can_manage_project(user, project_role):
        raise HTTPException(status_code=403, detail="You cannot manage this project's members.")

    verified_users = await verify_org_users(session, user.organization_id, [payload.user_id])
    member_user = verified_users[0]
    existing = await session.scalar(
        select(ProjectMember).where(
            ProjectMember.project_id == project_id,
            ProjectMember.user_id == payload.user_id,
        )
    )
    if existing is not None:
        raise HTTPException(status_code=409, detail="This employee is already a project member.")

    membership = ProjectMember(
        project_id=project_id,
        user_id=payload.user_id,
        role=payload.role,
    )
    session.add(membership)
    record_activity(
        session,
        organization_id=user.organization_id,
        project_id=project_id,
        actor_id=user.id,
        event_type="project.member_added",
        target_type="user",
        target_id=membership.user_id,
        summary="Added a project member",
        details={
            "member_role": membership.role.value,
            "resource_label": member_user.full_name,
        },
    )
    await session.commit()
    await session.refresh(membership)
    return await _member_read(session, membership)

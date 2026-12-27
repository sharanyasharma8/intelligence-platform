from uuid import UUID

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from daurcomm_api.dependencies import CurrentUser, SessionDep
from daurcomm_api.models import Task, TaskAssignee, User
from daurcomm_api.schemas import TaskCreate, TaskRead, TaskUpdate, UserRead
from daurcomm_api.services import (
    can_manage_project,
    get_accessible_project,
    get_task_for_user,
    task_assignee_ids,
    verify_project_members,
)

router = APIRouter(tags=["tasks"])


@router.get("/projects/{project_id}/tasks", response_model=list[TaskRead])
async def list_tasks(
    project_id: UUID,
    session: SessionDep,
    user: CurrentUser,
) -> list[TaskRead]:
    await get_accessible_project(session, user, project_id)
    tasks = await session.scalars(
        select(Task).where(Task.project_id == project_id).order_by(Task.created_at.desc())
    )
    return [TaskRead.model_validate(item) for item in tasks]


@router.post(
    "/projects/{project_id}/tasks",
    response_model=TaskRead,
    status_code=status.HTTP_201_CREATED,
)
async def create_task(
    project_id: UUID,
    payload: TaskCreate,
    session: SessionDep,
    user: CurrentUser,
) -> TaskRead:
    _, project_role = await get_accessible_project(session, user, project_id)
    if not can_manage_project(user, project_role):
        raise HTTPException(status_code=403, detail="You cannot create tasks in this project.")

    await verify_project_members(session, project_id, payload.assignee_ids)
    task = Task(
        organization_id=user.organization_id,
        project_id=project_id,
        created_by_id=user.id,
        title=payload.title.strip(),
        description=payload.description,
        priority=payload.priority,
        due_at=payload.due_at,
    )
    session.add(task)
    await session.flush()
    for assignee_id in payload.assignee_ids:
        session.add(TaskAssignee(task_id=task.id, user_id=assignee_id))
    await session.commit()
    await session.refresh(task)
    return TaskRead.model_validate(task)


@router.patch("/tasks/{task_id}", response_model=TaskRead)
async def update_task(
    task_id: UUID,
    payload: TaskUpdate,
    session: SessionDep,
    user: CurrentUser,
) -> TaskRead:
    task, project_role = await get_task_for_user(session, user, task_id)
    changes = payload.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=422, detail="Provide at least one field to update.")

    can_manage = can_manage_project(user, project_role)
    if not can_manage:
        assignee = await session.scalar(
            select(TaskAssignee).where(
                TaskAssignee.task_id == task.id,
                TaskAssignee.user_id == user.id,
            )
        )
        if assignee is None or set(changes) != {"status"}:
            raise HTTPException(
                status_code=403,
                detail="Project members may only update the status of tasks assigned to them.",
            )

    for field, value in changes.items():
        setattr(task, field, value.strip() if field == "title" and value else value)
    await session.commit()
    await session.refresh(task)
    return TaskRead.model_validate(task)


@router.get("/tasks/{task_id}/assignees", response_model=list[UserRead])
async def list_task_assignees(
    task_id: UUID,
    session: SessionDep,
    user: CurrentUser,
) -> list[UserRead]:
    task, _ = await get_task_for_user(session, user, task_id)
    user_ids = await task_assignee_ids(session, task.id)
    if not user_ids:
        return []
    employees = await session.scalars(select(User).where(User.id.in_(user_ids)))
    return [UserRead.model_validate(employee) for employee in employees]


@router.put("/tasks/{task_id}/assignees", response_model=list[UserRead])
async def replace_task_assignees(
    task_id: UUID,
    assignee_ids: list[UUID],
    session: SessionDep,
    user: CurrentUser,
) -> list[UserRead]:
    task, project_role = await get_task_for_user(session, user, task_id)
    if not can_manage_project(user, project_role):
        raise HTTPException(status_code=403, detail="You cannot reassign this task.")
    if len(assignee_ids) > 20:
        raise HTTPException(status_code=422, detail="A task can have at most 20 assignees.")

    await verify_project_members(session, task.project_id, assignee_ids)
    current = await session.scalars(select(TaskAssignee).where(TaskAssignee.task_id == task_id))
    for assignment in list(current):
        await session.delete(assignment)
    for assignee_id in assignee_ids:
        session.add(TaskAssignee(task_id=task_id, user_id=assignee_id))
    await session.commit()

    employees = await session.scalars(select(User).where(User.id.in_(assignee_ids)))
    return [UserRead.model_validate(employee) for employee in employees]

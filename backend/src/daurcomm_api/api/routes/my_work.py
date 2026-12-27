from uuid import UUID

from fastapi import APIRouter
from sqlalchemy import select

from daurcomm_api.dependencies import CurrentUser, SessionDep
from daurcomm_api.models import Project, Task, TaskAssignee
from daurcomm_api.schemas import MyTaskRead

router = APIRouter(prefix="/my-work", tags=["my work"])


@router.get("/tasks", response_model=list[MyTaskRead])
async def list_my_tasks(session: SessionDep, user: CurrentUser) -> list[MyTaskRead]:
    rows = await session.execute(
        select(Task, Project.name)
        .join(TaskAssignee, TaskAssignee.task_id == Task.id)
        .join(Project, Project.id == Task.project_id)
        .where(
            TaskAssignee.user_id == user.id,
            Task.organization_id == user.organization_id,
        )
        .order_by(Task.due_at.asc().nullslast(), Task.created_at.desc())
    )
    return [
        MyTaskRead.model_validate(task).model_copy(update={"project_name": project_name})
        for task, project_name in rows
    ]

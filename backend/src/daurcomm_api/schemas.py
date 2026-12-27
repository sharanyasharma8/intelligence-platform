import re
from typing import Any
from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from daurcomm_api.models import (
    ProjectRole,
    ProjectStatus,
    TaskPriority,
    TaskStatus,
    UserRole,
)


class APIModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class LoginRequest(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=1, max_length=128)
    organization_slug: str = Field(default="daurcomm", min_length=2, max_length=80)

    @field_validator("email")
    @classmethod
    def normalise_email(cls, value: str) -> str:
        value = value.strip().lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
            raise ValueError("Enter a valid email address.")
        return value

    @field_validator("organization_slug")
    @classmethod
    def normalise_organization_slug(cls, value: str) -> str:
        value = value.strip().lower()
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", value):
            raise ValueError("Enter a valid organisation identifier.")
        return value


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=12, max_length=128)


class UserCreate(BaseModel):
    email: str = Field(min_length=5, max_length=254)
    full_name: str = Field(min_length=2, max_length=160)
    role: UserRole = UserRole.EMPLOYEE
    temporary_password: str = Field(min_length=12, max_length=128)

    @field_validator("email")
    @classmethod
    def normalise_email(cls, value: str) -> str:
        value = value.strip().lower()
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
            raise ValueError("Enter a valid email address.")
        return value

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Enter the employee's full name.")
        return value


class UserRead(APIModel):
    id: UUID
    email: str
    full_name: str
    role: UserRole
    is_active: bool
    password_change_required: bool
    created_at: datetime


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=5000)

    @field_validator("name")
    @classmethod
    def normalise_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Project name must contain at least two characters.")
        return value


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)
    description: str | None = Field(default=None, max_length=5000)
    status: ProjectStatus | None = None

    @model_validator(mode="after")
    def validate_patch(self) -> "ProjectUpdate":
        if "name" in self.model_fields_set and self.name is None:
            raise ValueError("Project name cannot be cleared.")
        if self.name is not None:
            self.name = self.name.strip()
            if len(self.name) < 2:
                raise ValueError("Project name must contain at least two characters.")
        if "status" in self.model_fields_set and self.status is None:
            raise ValueError("Project status cannot be cleared.")
        return self


class ProjectRead(APIModel):
    id: UUID
    name: str
    description: str | None
    status: ProjectStatus
    owner_id: UUID
    created_at: datetime
    updated_at: datetime


class ProjectMemberCreate(BaseModel):
    user_id: UUID
    role: ProjectRole = ProjectRole.MEMBER

    @field_validator("role")
    @classmethod
    def cannot_assign_owner_role(cls, value: ProjectRole) -> ProjectRole:
        if value == ProjectRole.OWNER:
            raise ValueError("Project ownership is assigned when the project is created.")
        return value


class ProjectMemberRead(BaseModel):
    user_id: UUID
    role: ProjectRole
    email: str
    full_name: str
    is_active: bool


class TaskCreate(BaseModel):
    title: str = Field(min_length=2, max_length=220)
    description: str | None = Field(default=None, max_length=10000)
    priority: TaskPriority = TaskPriority.NORMAL
    due_at: datetime | None = None
    assignee_ids: list[UUID] = Field(default_factory=list, max_length=20)

    @field_validator("title")
    @classmethod
    def normalise_title(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Task title must contain at least two characters.")
        return value

    @field_validator("due_at")
    @classmethod
    def due_date_must_have_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.utcoffset() is None:
            raise ValueError("Task due dates must include a timezone.")
        return value

    @field_validator("assignee_ids")
    @classmethod
    def assignees_must_be_unique(cls, values: list[UUID]) -> list[UUID]:
        if len(values) != len(set(values)):
            raise ValueError("Duplicate task assignees are not allowed.")
        return values


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=220)
    description: str | None = Field(default=None, max_length=10000)
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    due_at: datetime | None = None

    @model_validator(mode="after")
    def validate_patch(self) -> "TaskUpdate":
        if "title" in self.model_fields_set and self.title is None:
            raise ValueError("Task title cannot be cleared.")
        if self.title is not None:
            self.title = self.title.strip()
            if len(self.title) < 2:
                raise ValueError("Task title must contain at least two characters.")
        if "status" in self.model_fields_set and self.status is None:
            raise ValueError("Task status cannot be cleared.")
        if "priority" in self.model_fields_set and self.priority is None:
            raise ValueError("Task priority cannot be cleared.")
        return self

    @field_validator("due_at")
    @classmethod
    def due_date_must_have_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.utcoffset() is None:
            raise ValueError("Task due dates must include a timezone.")
        return value


class TaskRead(APIModel):
    id: UUID
    project_id: UUID
    title: str
    description: str | None
    status: TaskStatus
    priority: TaskPriority
    due_at: datetime | None
    created_by_id: UUID
    created_at: datetime
    updated_at: datetime


class MyTaskRead(TaskRead):
    project_name: str


class UserStatusUpdate(BaseModel):
    is_active: bool



class ActivityRead(BaseModel):
    id: UUID
    event_type: str
    target_type: str
    target_id: UUID | None
    summary: str
    details: dict[str, Any]
    actor_id: UUID | None
    actor_name: str | None
    created_at: datetime

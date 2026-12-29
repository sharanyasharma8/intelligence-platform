import re
from datetime import date, datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from daurcomm_api.models import (
    CampaignCostType,
    CampaignMetricDefinition,
    CampaignStatus,
    CampaignType,
    CommunicationChannel,
    DeliverableReviewDecision,
    DeliverableStatus,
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



class ClientCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    industry: str | None = Field(default=None, max_length=120)
    website: str | None = Field(default=None, max_length=255)

    @field_validator("name")
    @classmethod
    def normalise_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Client name must contain at least two characters.")
        return value


class ClientRead(APIModel):
    id: UUID
    name: str
    industry: str | None
    website: str | None
    created_at: datetime


class ClientContactCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    job_title: str | None = Field(default=None, max_length=120)
    email: str | None = Field(default=None, max_length=254)
    phone: str | None = Field(default=None, max_length=40)
    preferred_channel: CommunicationChannel = CommunicationChannel.NO_PREFERENCE
    preferred_language: str | None = Field(default=None, max_length=80)
    notes: str | None = Field(default=None, max_length=2000)
    is_primary: bool = False

    @field_validator("name")
    @classmethod
    def normalise_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Contact name must contain at least two characters.")
        return value

    @field_validator("email")
    @classmethod
    def normalise_email(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip().lower()
        if not value:
            return None
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
            raise ValueError("Enter a valid email address.")
        return value

    @field_validator("phone")
    @classmethod
    def normalise_phone(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = re.sub(r"\s+", " ", value.strip())
        return value or None

    @field_validator("job_title", "preferred_language")
    @classmethod
    def normalise_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @field_validator("notes")
    @classmethod
    def normalise_notes(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @model_validator(mode="after")
    def validate_preferred_channel(self) -> "ClientContactCreate":
        if not self.email and not self.phone:
            raise ValueError("Add an email address or phone number.")
        if self.preferred_channel == CommunicationChannel.EMAIL and not self.email:
            raise ValueError("An email address is required for the email preference.")
        if (
            self.preferred_channel in {CommunicationChannel.PHONE, CommunicationChannel.WHATSAPP}
            and not self.phone
        ):
            raise ValueError("A phone number is required for this preference.")
        return self


class ClientContactUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)
    job_title: str | None = Field(default=None, max_length=120)
    email: str | None = Field(default=None, max_length=254)
    phone: str | None = Field(default=None, max_length=40)
    preferred_channel: CommunicationChannel | None = None
    preferred_language: str | None = Field(default=None, max_length=80)
    notes: str | None = Field(default=None, max_length=2000)
    is_primary: bool | None = None
    is_active: bool | None = None

    @field_validator("name")
    @classmethod
    def normalise_name(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Contact name must contain at least two characters.")
        return value

    @field_validator("email")
    @classmethod
    def normalise_email(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip().lower()
        if not value:
            return None
        if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
            raise ValueError("Enter a valid email address.")
        return value

    @field_validator("phone")
    @classmethod
    def normalise_phone(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = re.sub(r"\s+", " ", value.strip())
        return value or None

    @field_validator("job_title", "preferred_language")
    @classmethod
    def normalise_optional_text(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @field_validator("notes")
    @classmethod
    def normalise_notes(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


class ClientContactRead(APIModel):
    id: UUID
    client_id: UUID
    name: str
    job_title: str | None
    email: str | None
    phone: str | None
    preferred_channel: CommunicationChannel
    preferred_language: str | None
    notes: str | None
    is_primary: bool
    is_active: bool
    created_by_id: UUID
    updated_by_id: UUID | None
    created_at: datetime
    updated_at: datetime


class BrandCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    category: str | None = Field(default=None, max_length=120)
    website: str | None = Field(default=None, max_length=255)

    @field_validator("name")
    @classmethod
    def normalise_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Brand name must contain at least two characters.")
        return value


class BrandRead(APIModel):
    id: UUID
    client_id: UUID
    name: str
    category: str | None
    website: str | None
    created_at: datetime


class CampaignCreate(BaseModel):
    name: str = Field(min_length=2, max_length=180)
    client_id: UUID
    brand_id: UUID | None = None
    project_id: UUID
    campaign_type: CampaignType
    objective: str | None = Field(default=None, max_length=5000)
    budget_amount: Decimal | None = Field(default=None, ge=0, max_digits=14, decimal_places=2)
    budget_currency: str | None = Field(default=None, min_length=3, max_length=3)
    start_date: date | None = None
    end_date: date | None = None

    @field_validator("name")
    @classmethod
    def normalise_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Campaign name must contain at least two characters.")
        return value

    @model_validator(mode="after")
    def validate_campaign_fields(self) -> "CampaignCreate":
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("Campaign end date cannot be before its start date.")
        if self.budget_amount is not None and self.budget_currency is None:
            raise ValueError("A currency is required when a campaign budget is set.")
        if self.budget_currency is not None:
            currency = self.budget_currency.strip().upper()
            if not re.fullmatch(r"[A-Z]{3}", currency):
                raise ValueError("Enter a three-letter currency code.")
            self.budget_currency = currency
        return self


class CampaignUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=180)
    brand_id: UUID | None = None
    campaign_type: CampaignType | None = None
    status: CampaignStatus | None = None
    objective: str | None = Field(default=None, max_length=5000)
    budget_amount: Decimal | None = Field(default=None, ge=0, max_digits=14, decimal_places=2)
    budget_currency: str | None = Field(default=None, min_length=3, max_length=3)
    start_date: date | None = None
    end_date: date | None = None

    @model_validator(mode="after")
    def validate_patch(self) -> "CampaignUpdate":
        if "name" in self.model_fields_set and self.name is None:
            raise ValueError("Campaign name cannot be cleared.")
        if self.name is not None:
            self.name = self.name.strip()
            if len(self.name) < 2:
                raise ValueError("Campaign name must contain at least two characters.")
        if "status" in self.model_fields_set and self.status is None:
            raise ValueError("Campaign status cannot be cleared.")
        if "campaign_type" in self.model_fields_set and self.campaign_type is None:
            raise ValueError("Campaign type cannot be cleared.")
        if "budget_currency" in self.model_fields_set and self.budget_currency is not None:
            self.budget_currency = self.budget_currency.strip().upper()
            if not re.fullmatch(r"[A-Z]{3}", self.budget_currency):
                raise ValueError("Enter a three-letter currency code.")
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValueError("Campaign end date cannot be before its start date.")
        return self


class CampaignRead(BaseModel):
    id: UUID
    client_id: UUID
    client_name: str
    brand_id: UUID | None
    brand_name: str | None
    project_id: UUID
    project_name: str
    name: str
    campaign_type: CampaignType
    status: CampaignStatus
    objective: str | None
    budget_amount: Decimal | None
    budget_currency: str | None
    start_date: date | None
    end_date: date | None
    created_by_id: UUID
    created_at: datetime
    updated_at: datetime



class DeliverableCreate(BaseModel):
    title: str = Field(min_length=2, max_length=220)
    description: str | None = Field(default=None, max_length=5000)
    deliverable_type: str = Field(min_length=2, max_length=80)
    quantity: int = Field(default=1, ge=1, le=1000)
    due_date: date | None = None
    owner_id: UUID

    @field_validator("title", "deliverable_type")
    @classmethod
    def normalise_text(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("This field must contain at least two characters.")
        return value


class DeliverableUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=220)
    description: str | None = Field(default=None, max_length=5000)
    deliverable_type: str | None = Field(default=None, min_length=2, max_length=80)
    quantity: int | None = Field(default=None, ge=1, le=1000)
    due_date: date | None = None
    owner_id: UUID | None = None

    @model_validator(mode="after")
    def validate_patch(self) -> "DeliverableUpdate":
        for field in ("title", "deliverable_type", "quantity", "owner_id"):
            if field in self.model_fields_set and getattr(self, field) is None:
                raise ValueError(f"{field.replace('_', ' ').capitalize()} cannot be cleared.")
        if self.title is not None:
            self.title = self.title.strip()
            if len(self.title) < 2:
                raise ValueError("Deliverable title must contain at least two characters.")
        if self.deliverable_type is not None:
            self.deliverable_type = self.deliverable_type.strip()
            if len(self.deliverable_type) < 2:
                raise ValueError("Deliverable type must contain at least two characters.")
        return self


class DeliverableRead(BaseModel):
    id: UUID
    campaign_id: UUID
    project_id: UUID
    owner_id: UUID
    owner_name: str
    owner_email: str
    created_by_id: UUID
    title: str
    description: str | None
    deliverable_type: str
    quantity: int
    due_date: date | None
    status: DeliverableStatus
    submitted_at: datetime | None
    created_at: datetime
    updated_at: datetime


class DeliverableReviewCreate(BaseModel):
    decision: DeliverableReviewDecision
    comment: str | None = Field(default=None, max_length=2000)

    @field_validator("comment")
    @classmethod
    def normalise_comment(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @model_validator(mode="after")
    def require_change_request_comment(self) -> "DeliverableReviewCreate":
        if self.decision == DeliverableReviewDecision.CHANGES_REQUESTED and not self.comment:
            raise ValueError("Add a comment explaining the changes required.")
        return self


class DeliverableReviewRead(BaseModel):
    id: UUID
    deliverable_id: UUID
    reviewer_id: UUID
    reviewer_name: str
    decision: DeliverableReviewDecision
    comment: str | None
    created_at: datetime



class CampaignMetricDefinitionCreate(BaseModel):
    code: str = Field(min_length=2, max_length=80)
    name: str = Field(min_length=2, max_length=120)
    platform: str = Field(min_length=2, max_length=60)
    unit: str = Field(min_length=1, max_length=40)
    definition_notes: str = Field(min_length=2, max_length=2000)

    @field_validator("code")
    @classmethod
    def normalise_code(cls, value: str) -> str:
        value = value.strip().lower()
        if not re.fullmatch(r"[a-z0-9]+(?:_[a-z0-9]+)*", value):
            raise ValueError("Use lowercase letters, numbers and underscores for the metric code.")
        return value

    @field_validator("name", "platform", "unit", "definition_notes")
    @classmethod
    def normalise_text(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 1:
            raise ValueError("This metric field cannot be blank.")
        return value


class CampaignMetricDefinitionRead(APIModel):
    id: UUID
    code: str
    name: str
    platform: str
    unit: str
    definition_notes: str
    version: int
    created_by_id: UUID
    created_at: datetime


class CampaignMetricObservationCreate(BaseModel):
    metric_definition_id: UUID
    value: Decimal = Field(max_digits=18, decimal_places=4)
    period_start: date
    period_end: date
    source_name: str = Field(min_length=2, max_length=120)
    source_reference: str = Field(min_length=2, max_length=255)
    source_snapshot_on: date | None = None
    attribution_notes: str | None = Field(default=None, max_length=2000)

    @field_validator("source_name", "source_reference")
    @classmethod
    def normalise_source_text(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Source name and reference must contain at least two characters.")
        return value

    @field_validator("attribution_notes")
    @classmethod
    def normalise_attribution_notes(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None

    @model_validator(mode="after")
    def validate_period(self) -> "CampaignMetricObservationCreate":
        if self.period_end < self.period_start:
            raise ValueError("Metric period end cannot be before its start.")
        return self


class CampaignMetricObservationRead(APIModel):
    id: UUID
    campaign_id: UUID
    definition: CampaignMetricDefinitionRead
    value: Decimal
    period_start: date
    period_end: date
    source_name: str
    source_reference: str
    source_snapshot_on: date | None
    attribution_notes: str | None
    created_by_id: UUID
    created_by_name: str
    created_at: datetime



class CampaignCostCreate(BaseModel):
    entry_type: CampaignCostType
    category: str = Field(min_length=2, max_length=80)
    amount: Decimal = Field(gt=0, max_digits=14, decimal_places=2)
    currency: str = Field(min_length=3, max_length=3)
    description: str | None = Field(default=None, max_length=2000)
    source_reference: str | None = Field(default=None, max_length=180)
    incurred_on: date

    @field_validator("category")
    @classmethod
    def normalise_category(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Cost category must contain at least two characters.")
        return value

    @field_validator("currency")
    @classmethod
    def normalise_currency(cls, value: str) -> str:
        value = value.strip().upper()
        if not re.fullmatch(r"[A-Z]{3}", value):
            raise ValueError("Enter a three-letter currency code.")
        return value

    @field_validator("source_reference")
    @classmethod
    def normalise_reference(cls, value: str | None) -> str | None:
        if value is None:
            return None
        value = value.strip()
        return value or None


class CampaignCostRead(BaseModel):
    id: UUID
    campaign_id: UUID
    entry_type: CampaignCostType
    category: str
    amount: Decimal
    currency: str
    description: str | None
    source_reference: str | None
    incurred_on: date
    created_by_id: UUID
    created_by_name: str
    created_at: datetime


class CampaignFinancialSummary(BaseModel):
    campaign_id: UUID
    budget_amount: Decimal | None
    currency: str | None
    total_charges: Decimal
    total_credits: Decimal
    net_spend: Decimal
    remaining_budget: Decimal | None
    entry_count: int

import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from daurcomm_api.db import get_session
from daurcomm_api.main import create_app
from daurcomm_api.models import Base, Organization, User, UserRole
from daurcomm_api.security import hash_password


@pytest.fixture
async def deliverable_client():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    organization_id = uuid.uuid4()
    users = {
        "admin": uuid.uuid4(),
        "manager": uuid.uuid4(),
        "employee": uuid.uuid4(),
        "outsider": uuid.uuid4(),
    }
    credentials = {
        "admin": ("admin@daurcomm.test", "Admin-password-123", UserRole.ADMIN),
        "manager": ("manager@daurcomm.test", "Manager-password-123", UserRole.MANAGER),
        "employee": ("employee@daurcomm.test", "Employee-password-123", UserRole.EMPLOYEE),
        "outsider": ("outsider@daurcomm.test", "Outsider-password-123", UserRole.EMPLOYEE),
    }
    async with factory() as session:
        session.add(Organization(id=organization_id, name="DaurComm", slug="daurcomm"))
        for key, (email, password, role) in credentials.items():
            session.add(
                User(
                    id=users[key],
                    organization_id=organization_id,
                    email=email,
                    full_name=f"{key.title()} User",
                    password_hash=hash_password(password),
                    role=role,
                )
            )
        await session.commit()

    async def override_session():
        async with factory() as session:
            yield session

    application = create_app()
    application.dependency_overrides[get_session] = override_session
    transport = ASGITransport(app=application)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield {"client": client, "users": users}

    application.dependency_overrides.clear()
    await engine.dispose()


async def login(client: AsyncClient, email: str, password: str) -> dict[str, str]:
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


async def create_campaign(client: AsyncClient, manager_headers: dict[str, str]) -> tuple[str, str]:
    account = await client.post(
        "/api/v1/clients",
        headers=manager_headers,
        json={"name": "Sample Client"},
    )
    assert account.status_code == 201
    project = await client.post(
        "/api/v1/projects",
        headers=manager_headers,
        json={"name": "Sample Campaign Delivery"},
    )
    assert project.status_code == 201
    campaign = await client.post(
        "/api/v1/campaigns",
        headers=manager_headers,
        json={
            "name": "Creator Launch",
            "client_id": account.json()["id"],
            "project_id": project.json()["id"],
            "campaign_type": "influencer",
        },
    )
    assert campaign.status_code == 201
    return campaign.json()["id"], project.json()["id"]


async def add_employee(
    client: AsyncClient,
    manager_headers: dict[str, str],
    project_id: str,
    employee_id: uuid.UUID,
) -> None:
    response = await client.post(
        f"/api/v1/projects/{project_id}/members",
        headers=manager_headers,
        json={"user_id": str(employee_id), "role": "member"},
    )
    assert response.status_code == 201


@pytest.mark.asyncio
async def test_deliverable_submission_changes_and_approval_history(deliverable_client):
    client = deliverable_client["client"]
    users = deliverable_client["users"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    employee_headers = await login(client, "employee@daurcomm.test", "Employee-password-123")
    outsider_headers = await login(client, "outsider@daurcomm.test", "Outsider-password-123")

    campaign_id, project_id = await create_campaign(client, manager_headers)
    await add_employee(client, manager_headers, project_id, users["employee"])

    created = await client.post(
        f"/api/v1/campaigns/{campaign_id}/deliverables",
        headers=manager_headers,
        json={
            "title": "Instagram reel",
            "description": "One edited vertical video.",
            "deliverable_type": "reel",
            "quantity": 1,
            "due_date": "2027-01-20",
            "owner_id": str(users["employee"]),
        },
    )
    assert created.status_code == 201
    deliverable_id = created.json()["id"]
    assert created.json()["owner_name"] == "Employee User"
    assert created.json()["status"] == "planned"
    assert created.json()["due_date"] == "2027-01-20"

    visible = await client.get(
        f"/api/v1/campaigns/{campaign_id}/deliverables",
        headers=employee_headers,
    )
    assert visible.status_code == 200
    assert [item["id"] for item in visible.json()] == [deliverable_id]

    hidden = await client.get(
        f"/api/v1/deliverables/{deliverable_id}",
        headers=outsider_headers,
    )
    assert hidden.status_code == 404

    employee_create_denied = await client.post(
        f"/api/v1/campaigns/{campaign_id}/deliverables",
        headers=employee_headers,
        json={
            "title": "Unapproved new work",
            "deliverable_type": "story",
            "owner_id": str(users["employee"]),
        },
    )
    assert employee_create_denied.status_code == 403

    started = await client.post(
        f"/api/v1/deliverables/{deliverable_id}/start",
        headers=employee_headers,
    )
    assert started.status_code == 200
    assert started.json()["status"] == "in_progress"

    submitted = await client.post(
        f"/api/v1/deliverables/{deliverable_id}/submit",
        headers=employee_headers,
    )
    assert submitted.status_code == 200
    assert submitted.json()["status"] == "submitted"
    assert submitted.json()["submitted_at"] is not None

    self_review = await client.post(
        f"/api/v1/deliverables/{deliverable_id}/reviews",
        headers=employee_headers,
        json={"decision": "approved"},
    )
    assert self_review.status_code == 403

    missing_comment = await client.post(
        f"/api/v1/deliverables/{deliverable_id}/reviews",
        headers=manager_headers,
        json={"decision": "changes_requested"},
    )
    assert missing_comment.status_code == 422

    requested = await client.post(
        f"/api/v1/deliverables/{deliverable_id}/reviews",
        headers=manager_headers,
        json={
            "decision": "changes_requested",
            "comment": "Please add subtitles and correct the end card.",
        },
    )
    assert requested.status_code == 201
    assert requested.json()["reviewer_name"] == "Manager User"

    after_request = await client.get(
        f"/api/v1/deliverables/{deliverable_id}",
        headers=employee_headers,
    )
    assert after_request.json()["status"] == "changes_requested"

    restarted = await client.post(
        f"/api/v1/deliverables/{deliverable_id}/start",
        headers=employee_headers,
    )
    assert restarted.status_code == 200
    resubmitted = await client.post(
        f"/api/v1/deliverables/{deliverable_id}/submit",
        headers=employee_headers,
    )
    assert resubmitted.status_code == 200

    approved = await client.post(
        f"/api/v1/deliverables/{deliverable_id}/reviews",
        headers=manager_headers,
        json={"decision": "approved", "comment": "Approved after revisions."},
    )
    assert approved.status_code == 201
    final_item = await client.get(
        f"/api/v1/deliverables/{deliverable_id}",
        headers=employee_headers,
    )
    assert final_item.json()["status"] == "approved"

    history = await client.get(
        f"/api/v1/deliverables/{deliverable_id}/reviews",
        headers=employee_headers,
    )
    assert history.status_code == 200
    assert [item["decision"] for item in history.json()] == [
        "changes_requested",
        "approved",
    ]
    assert history.json()[0]["comment"] == "Please add subtitles and correct the end card."
    assert history.json()[1]["comment"] == "Approved after revisions."

    edit_after_approval = await client.patch(
        f"/api/v1/deliverables/{deliverable_id}",
        headers=manager_headers,
        json={"title": "Changed after approval"},
    )
    assert edit_after_approval.status_code == 409

    activity = await client.get(
        f"/api/v1/projects/{project_id}/activity",
        headers=employee_headers,
    )
    event_types = [item["event_type"] for item in activity.json()]
    assert "deliverable.created" in event_types
    assert event_types.count("deliverable.submitted") == 2
    assert event_types.count("deliverable.reviewed") == 2


@pytest.mark.asyncio
async def test_deliverable_owner_must_be_active_project_member(deliverable_client):
    client = deliverable_client["client"]
    users = deliverable_client["users"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    campaign_id, _ = await create_campaign(client, manager_headers)

    invalid_owner = await client.post(
        f"/api/v1/campaigns/{campaign_id}/deliverables",
        headers=manager_headers,
        json={
            "title": "Press release",
            "deliverable_type": "press release",
            "owner_id": str(users["outsider"]),
        },
    )
    assert invalid_owner.status_code == 422


@pytest.mark.asyncio
async def test_assigned_employee_cannot_change_deliverable_definition(deliverable_client):
    client = deliverable_client["client"]
    users = deliverable_client["users"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    employee_headers = await login(client, "employee@daurcomm.test", "Employee-password-123")
    campaign_id, project_id = await create_campaign(client, manager_headers)
    await add_employee(client, manager_headers, project_id, users["employee"])

    created = await client.post(
        f"/api/v1/campaigns/{campaign_id}/deliverables",
        headers=manager_headers,
        json={
            "title": "Campaign report",
            "deliverable_type": "report",
            "owner_id": str(users["employee"]),
        },
    )
    assert created.status_code == 201

    denied = await client.patch(
        f"/api/v1/deliverables/{created.json()['id']}",
        headers=employee_headers,
        json={"due_date": "2027-02-01"},
    )
    assert denied.status_code == 403


@pytest.mark.asyncio
async def test_deliverable_owner_cannot_approve_their_own_work(deliverable_client):
    client = deliverable_client["client"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    campaign_id, _ = await create_campaign(client, manager_headers)

    created = await client.post(
        f"/api/v1/campaigns/{campaign_id}/deliverables",
        headers=manager_headers,
        json={
            "title": "Campaign plan",
            "deliverable_type": "plan",
            "owner_id": str(deliverable_client["users"]["manager"]),
        },
    )
    assert created.status_code == 201
    deliverable_id = created.json()["id"]

    started = await client.post(
        f"/api/v1/deliverables/{deliverable_id}/start",
        headers=manager_headers,
    )
    assert started.status_code == 200
    submitted = await client.post(
        f"/api/v1/deliverables/{deliverable_id}/submit",
        headers=manager_headers,
    )
    assert submitted.status_code == 200

    denied = await client.post(
        f"/api/v1/deliverables/{deliverable_id}/reviews",
        headers=manager_headers,
        json={"decision": "approved"},
    )
    assert denied.status_code == 403

@pytest.mark.asyncio
async def test_reassigning_deliverable_resets_workflow_state(deliverable_client):
    client = deliverable_client["client"]
    users = deliverable_client["users"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    employee_headers = await login(client, "employee@daurcomm.test", "Employee-password-123")
    campaign_id, project_id = await create_campaign(client, manager_headers)
    await add_employee(client, manager_headers, project_id, users["employee"])

    created = await client.post(
        f"/api/v1/campaigns/{campaign_id}/deliverables",
        headers=manager_headers,
        json={
            "title": "Creator story",
            "deliverable_type": "story",
            "owner_id": str(users["employee"]),
        },
    )
    assert created.status_code == 201
    deliverable_id = created.json()["id"]

    started = await client.post(
        f"/api/v1/deliverables/{deliverable_id}/start",
        headers=employee_headers,
    )
    assert started.status_code == 200
    assert started.json()["status"] == "in_progress"

    reassigned = await client.patch(
        f"/api/v1/deliverables/{deliverable_id}",
        headers=manager_headers,
        json={"owner_id": str(users["manager"])},
    )
    assert reassigned.status_code == 200
    assert reassigned.json()["owner_id"] == str(users["manager"])
    assert reassigned.json()["status"] == "planned"
    assert reassigned.json()["submitted_at"] is None

    old_owner_cannot_start = await client.post(
        f"/api/v1/deliverables/{deliverable_id}/start",
        headers=employee_headers,
    )
    assert old_owner_cannot_start.status_code == 403

    activity = await client.get(
        f"/api/v1/projects/{project_id}/activity",
        headers=manager_headers,
    )
    reassignment_event = next(
        event for event in activity.json()
        if event["event_type"] == "deliverable.updated"
    )
    assert reassignment_event["details"]["status_from"] == "in_progress"
    assert reassignment_event["details"]["status_to"] == "planned"


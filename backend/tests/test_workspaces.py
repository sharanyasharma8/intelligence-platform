import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from daurcomm_api.db import get_session
from daurcomm_api.main import create_app
from daurcomm_api.models import Base, Organization, ProjectRole, User, UserRole
from daurcomm_api.security import hash_password


@pytest.fixture
async def workspace_client():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    organization_id = uuid.uuid4()
    admin_id = uuid.uuid4()
    manager_id = uuid.uuid4()
    employee_id = uuid.uuid4()
    outsider_id = uuid.uuid4()
    other_organization_id = uuid.uuid4()
    other_employee_id = uuid.uuid4()

    async with factory() as session:
        session.add_all([
            Organization(id=organization_id, name="DaurComm", slug="daurcomm"),
            Organization(id=other_organization_id, name="Other Organisation", slug="other-org"),
        ])
        session.add_all(
            [
                User(
                    id=admin_id,
                    organization_id=organization_id,
                    email="admin@daurcomm.test",
                    full_name="Platform Admin",
                    password_hash=hash_password("Admin-password-123"),
                    role=UserRole.ADMIN,
                ),
                User(
                    id=manager_id,
                    organization_id=organization_id,
                    email="manager@daurcomm.test",
                    full_name="Project Manager",
                    password_hash=hash_password("Manager-password-123"),
                    role=UserRole.MANAGER,
                ),
                User(
                    id=employee_id,
                    organization_id=organization_id,
                    email="employee@daurcomm.test",
                    full_name="Project Employee",
                    password_hash=hash_password("Employee-password-123"),
                    role=UserRole.EMPLOYEE,
                ),
                User(
                    id=outsider_id,
                    organization_id=organization_id,
                    email="outsider@daurcomm.test",
                    full_name="Unauthorised Employee",
                    password_hash=hash_password("Outsider-password-123"),
                    role=UserRole.EMPLOYEE,
                ),
                User(
                    id=other_employee_id,
                    organization_id=other_organization_id,
                    email="employee@daurcomm.test",
                    full_name="Other Organisation Employee",
                    password_hash=hash_password("Other-password-123"),
                    role=UserRole.EMPLOYEE,
                ),
            ]
        )
        await session.commit()

    async def override_session():
        async with factory() as session:
            yield session

    application = create_app()
    application.dependency_overrides[get_session] = override_session
    transport = ASGITransport(app=application)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield {
            "client": client,
            "ids": {
                "admin": admin_id,
                "manager": manager_id,
                "employee": employee_id,
                "outsider": outsider_id,
                "other_employee": other_employee_id,
            },
        }

    application.dependency_overrides.clear()
    await engine.dispose()


async def login(client: AsyncClient, email: str, password: str) -> str:
    response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]


@pytest.mark.asyncio
async def test_project_membership_and_task_permissions(workspace_client):
    client = workspace_client["client"]
    ids = workspace_client["ids"]
    manager_token = await login(client, "manager@daurcomm.test", "Manager-password-123")
    employee_token = await login(client, "employee@daurcomm.test", "Employee-password-123")
    outsider_token = await login(client, "outsider@daurcomm.test", "Outsider-password-123")

    manager_headers = {"Authorization": f"Bearer {manager_token}"}
    employee_headers = {"Authorization": f"Bearer {employee_token}"}
    outsider_headers = {"Authorization": f"Bearer {outsider_token}"}

    created = await client.post(
        "/api/v1/projects",
        headers=manager_headers,
        json={"name": "Chaayos creator campaign", "description": "Internal delivery workspace"},
    )
    assert created.status_code == 201
    project_id = created.json()["id"]

    created_activity = await client.get(
        f"/api/v1/projects/{project_id}/activity",
        headers=manager_headers,
    )
    assert created_activity.status_code == 200
    assert [item["event_type"] for item in created_activity.json()] == ["project.created"]
    assert created_activity.json()[0]["actor_name"] == "Project Manager"
    assert created_activity.json()[0]["details"]["resource_label"] == "Chaayos creator campaign"

    outsider_list = await client.get("/api/v1/projects", headers=outsider_headers)
    assert outsider_list.status_code == 200
    assert outsider_list.json() == []

    denied_project = await client.get(f"/api/v1/projects/{project_id}", headers=outsider_headers)
    assert denied_project.status_code == 404

    added = await client.post(
        f"/api/v1/projects/{project_id}/members",
        headers=manager_headers,
        json={"user_id": str(ids["employee"]), "role": ProjectRole.MEMBER.value},
    )
    assert added.status_code == 201

    member_activity = await client.get(
        f"/api/v1/projects/{project_id}/activity",
        headers=manager_headers,
    )
    assert member_activity.status_code == 200
    assert member_activity.json()[0]["event_type"] == "project.member_added"
    assert member_activity.json()[0]["details"]["member_role"] == "member"
    assert member_activity.json()[0]["details"]["resource_label"] == "Project Employee"

    employee_activity = await client.get(
        f"/api/v1/projects/{project_id}/activity",
        headers=employee_headers,
    )
    assert employee_activity.status_code == 200
    assert len(employee_activity.json()) == 2

    cross_organisation_member = await client.post(
        f"/api/v1/projects/{project_id}/members",
        headers=manager_headers,
        json={"user_id": str(ids["other_employee"]), "role": ProjectRole.MEMBER.value},
    )
    assert cross_organisation_member.status_code == 422

    task = await client.post(
        f"/api/v1/projects/{project_id}/tasks",
        headers=manager_headers,
        json={
            "title": "Prepare creator shortlist",
            "priority": "high",
            "assignee_ids": [str(ids["employee"])],
        },
    )
    assert task.status_code == 201
    task_id = task.json()["id"]

    task_activity = await client.get(
        f"/api/v1/projects/{project_id}/activity",
        headers=manager_headers,
    )
    assert task_activity.json()[0]["event_type"] == "task.created"
    assert task_activity.json()[0]["details"]["assignee_count"] == 1
    assert task_activity.json()[0]["details"]["resource_label"] == "Prepare creator shortlist"

    status_update = await client.patch(
        f"/api/v1/tasks/{task_id}",
        headers=employee_headers,
        json={"status": "in_progress"},
    )
    assert status_update.status_code == 200
    assert status_update.json()["status"] == "in_progress"

    status_activity = await client.get(
        f"/api/v1/projects/{project_id}/activity",
        headers=employee_headers,
    )
    assert status_activity.json()[0]["event_type"] == "task.status_changed"
    assert status_activity.json()[0]["actor_name"] == "Project Employee"
    assert status_activity.json()[0]["details"]["status_from"] == "todo"
    assert status_activity.json()[0]["details"]["status_to"] == "in_progress"

    forbidden_edit = await client.patch(
        f"/api/v1/tasks/{task_id}",
        headers=employee_headers,
        json={"title": "Change task scope"},
    )
    assert forbidden_edit.status_code == 403

    forbidden_activity = await client.get(
        f"/api/v1/projects/{project_id}/activity",
        headers=manager_headers,
    )
    event_types = [item["event_type"] for item in forbidden_activity.json()]
    assert "task.updated" not in event_types

    outsider_activity = await client.get(
        f"/api/v1/projects/{project_id}/activity",
        headers=outsider_headers,
    )
    assert outsider_activity.status_code == 404

    outsider_task = await client.get(
        f"/api/v1/projects/{project_id}/tasks",
        headers=outsider_headers,
    )
    assert outsider_task.status_code == 404


@pytest.mark.asyncio
async def test_employee_cannot_create_projects_or_manage_directory(workspace_client):
    client = workspace_client["client"]
    token = await login(client, "employee@daurcomm.test", "Employee-password-123")
    headers = {"Authorization": f"Bearer {token}"}

    project = await client.post("/api/v1/projects", headers=headers, json={"name": "Restricted"})
    assert project.status_code == 403

    users = await client.get("/api/v1/organization/users", headers=headers)
    assert users.status_code == 403

    missing_token = await client.get("/api/v1/auth/me")
    assert missing_token.status_code == 401


@pytest.mark.asyncio
async def test_new_employee_must_change_initial_password(workspace_client):
    client = workspace_client["client"]
    admin_token = await login(client, "admin@daurcomm.test", "Admin-password-123")
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    created = await client.post(
        "/api/v1/organization/users",
        headers=admin_headers,
        json={
            "email": "newhire@daurcomm.test",
            "full_name": "New Hire",
            "role": "employee",
            "temporary_password": "Temporary-password-123",
        },
    )
    assert created.status_code == 201
    assert created.json()["password_change_required"] is True

    newhire_token = await login(client, "newhire@daurcomm.test", "Temporary-password-123")
    headers = {"Authorization": f"Bearer {newhire_token}"}
    blocked = await client.get("/api/v1/projects", headers=headers)
    assert blocked.status_code == 403

    changed = await client.post(
        "/api/v1/auth/change-password",
        headers=headers,
        json={
            "current_password": "Temporary-password-123",
            "new_password": "A-new-private-password-456",
        },
    )
    assert changed.status_code == 200
    assert changed.json()["password_change_required"] is False

    allowed = await client.get("/api/v1/projects", headers=headers)
    assert allowed.status_code == 200



@pytest.mark.asyncio
async def test_login_is_scoped_to_organisation(workspace_client):
    client = workspace_client["client"]

    default_org_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "employee@daurcomm.test", "password": "Employee-password-123"},
    )
    assert default_org_login.status_code == 200
    default_headers = {"Authorization": f"Bearer {default_org_login.json()['access_token']}"}
    default_user = await client.get("/api/v1/auth/me", headers=default_headers)
    assert default_user.json()["full_name"] == "Project Employee"

    other_org_login = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "employee@daurcomm.test",
            "password": "Other-password-123",
            "organization_slug": "other-org",
        },
    )
    assert other_org_login.status_code == 200
    other_headers = {"Authorization": f"Bearer {other_org_login.json()['access_token']}"}
    other_user = await client.get("/api/v1/auth/me", headers=other_headers)
    assert other_user.json()["full_name"] == "Other Organisation Employee"

    wrong_org_password = await client.post(
        "/api/v1/auth/login",
        json={
            "email": "employee@daurcomm.test",
            "password": "Employee-password-123",
            "organization_slug": "other-org",
        },
    )
    assert wrong_org_password.status_code == 401


@pytest.mark.asyncio
async def test_admin_can_deactivate_and_reactivate_employee(workspace_client):
    client = workspace_client["client"]
    admin_token = await login(client, "admin@daurcomm.test", "Admin-password-123")
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    created = await client.post(
        "/api/v1/organization/users",
        headers=admin_headers,
        json={
            "email": "newhire@daurcomm.test",
            "full_name": "New Hire",
            "role": "employee",
            "temporary_password": "Temporary-password-123",
        },
    )
    assert created.status_code == 201
    employee_id = created.json()["id"]
    old_token = await login(client, "newhire@daurcomm.test", "Temporary-password-123")
    old_headers = {"Authorization": f"Bearer {old_token}"}

    deactivated = await client.patch(
        f"/api/v1/organization/users/{employee_id}/status",
        headers=admin_headers,
        json={"is_active": False},
    )
    assert deactivated.status_code == 200
    assert deactivated.json()["is_active"] is False

    inactive_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "newhire@daurcomm.test", "password": "Temporary-password-123"},
    )
    assert inactive_login.status_code == 401
    inactive_session = await client.get("/api/v1/auth/me", headers=old_headers)
    assert inactive_session.status_code == 401

    directory = await client.get("/api/v1/organization/users", headers=admin_headers)
    directory_entry = next(item for item in directory.json() if item["id"] == employee_id)
    assert directory_entry["is_active"] is False

    reactivated = await client.patch(
        f"/api/v1/organization/users/{employee_id}/status",
        headers=admin_headers,
        json={"is_active": True},
    )
    assert reactivated.status_code == 200
    assert reactivated.json()["is_active"] is True

    revoked_session = await client.get("/api/v1/auth/me", headers=old_headers)
    assert revoked_session.status_code == 401

    active_login = await client.post(
        "/api/v1/auth/login",
        json={"email": "newhire@daurcomm.test", "password": "Temporary-password-123"},
    )
    assert active_login.status_code == 200

    self_deactivation = await client.patch(
        f"/api/v1/organization/users/{workspace_client['ids']['admin']}/status",
        headers=admin_headers,
        json={"is_active": False},
    )
    assert self_deactivation.status_code == 403


@pytest.mark.asyncio
async def test_activity_records_project_and_assignment_changes(workspace_client):
    client = workspace_client["client"]
    ids = workspace_client["ids"]
    manager_token = await login(client, "manager@daurcomm.test", "Manager-password-123")
    manager_headers = {"Authorization": f"Bearer {manager_token}"}

    created = await client.post(
        "/api/v1/projects",
        headers=manager_headers,
        json={"name": "Activity history project"},
    )
    assert created.status_code == 201
    project_id = created.json()["id"]

    added = await client.post(
        f"/api/v1/projects/{project_id}/members",
        headers=manager_headers,
        json={"user_id": str(ids["employee"]), "role": "member"},
    )
    assert added.status_code == 201

    task = await client.post(
        f"/api/v1/projects/{project_id}/tasks",
        headers=manager_headers,
        json={"title": "Track event history", "assignee_ids": [str(ids["employee"])]},
    )
    assert task.status_code == 201
    task_id = task.json()["id"]

    updated_project = await client.patch(
        f"/api/v1/projects/{project_id}",
        headers=manager_headers,
        json={"status": "on_hold"},
    )
    assert updated_project.status_code == 200
    assert updated_project.json()["status"] == "on_hold"

    replaced = await client.put(
        f"/api/v1/tasks/{task_id}/assignees",
        headers=manager_headers,
        json=[],
    )
    assert replaced.status_code == 200
    assert replaced.json() == []

    no_op_replace = await client.put(
        f"/api/v1/tasks/{task_id}/assignees",
        headers=manager_headers,
        json=[],
    )
    assert no_op_replace.status_code == 200

    history = await client.get(
        f"/api/v1/projects/{project_id}/activity",
        headers=manager_headers,
    )
    assert history.status_code == 200
    events = history.json()
    event_types = [event["event_type"] for event in events]
    assert len(events) == 5
    assert event_types[0] == "task.assignees_changed"
    assert "project.updated" in event_types
    assignment_event = events[0]
    assert assignment_event["details"]["added_count"] == 0
    assert assignment_event["details"]["removed_count"] == 1
    assert assignment_event["details"]["resource_label"] == "Track event history"

    paginated = await client.get(
        f"/api/v1/projects/{project_id}/activity?limit=1",
        headers=manager_headers,
    )
    assert paginated.status_code == 200
    assert len(paginated.json()) == 1
    assert paginated.json()[0]["id"] == events[0]["id"]

    empty_page = await client.get(
        f"/api/v1/projects/{project_id}/activity?offset=100",
        headers=manager_headers,
    )
    assert empty_page.status_code == 200
    assert empty_page.json() == []

    invalid_limit = await client.get(
        f"/api/v1/projects/{project_id}/activity?limit=101",
        headers=manager_headers,
    )
    assert invalid_limit.status_code == 422

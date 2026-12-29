import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from daurcomm_api.db import get_session
from daurcomm_api.main import create_app
from daurcomm_api.models import Base, Organization, User, UserRole
from daurcomm_api.security import hash_password


@pytest.fixture
async def marketing_client():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    organization_id = uuid.uuid4()
    admin_id = uuid.uuid4()
    manager_id = uuid.uuid4()
    employee_id = uuid.uuid4()
    outsider_id = uuid.uuid4()
    async with factory() as session:
        session.add(Organization(id=organization_id, name="DaurComm", slug="daurcomm"))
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
                    full_name="Campaign Manager",
                    password_hash=hash_password("Manager-password-123"),
                    role=UserRole.MANAGER,
                ),
                User(
                    id=employee_id,
                    organization_id=organization_id,
                    email="employee@daurcomm.test",
                    full_name="Campaign Employee",
                    password_hash=hash_password("Employee-password-123"),
                    role=UserRole.EMPLOYEE,
                ),
                User(
                    id=outsider_id,
                    organization_id=organization_id,
                    email="outsider@daurcomm.test",
                    full_name="Outside Employee",
                    password_hash=hash_password("Outsider-password-123"),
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
            },
        }

    application.dependency_overrides.clear()
    await engine.dispose()


async def login(client: AsyncClient, email: str, password: str) -> dict[str, str]:
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.mark.asyncio
async def test_client_brand_campaign_lifecycle_and_project_visibility(marketing_client):
    client = marketing_client["client"]
    ids = marketing_client["ids"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    employee_headers = await login(client, "employee@daurcomm.test", "Employee-password-123")
    outsider_headers = await login(client, "outsider@daurcomm.test", "Outsider-password-123")

    created_client = await client.post(
        "/api/v1/clients",
        headers=manager_headers,
        json={"name": "Chaayos", "industry": "Food and beverage"},
    )
    assert created_client.status_code == 201
    client_id = created_client.json()["id"]

    brand = await client.post(
        f"/api/v1/clients/{client_id}/brands",
        headers=manager_headers,
        json={"name": "Chaayos", "category": "Beverages"},
    )
    assert brand.status_code == 201
    brand_id = brand.json()["id"]

    second_client = await client.post(
        "/api/v1/clients",
        headers=manager_headers,
        json={"name": "Sanfe"},
    )
    assert second_client.status_code == 201

    project = await client.post(
        "/api/v1/projects",
        headers=manager_headers,
        json={"name": "Chaayos creator campaign"},
    )
    assert project.status_code == 201
    project_id = project.json()["id"]

    campaign_payload = {
        "name": "Delhi NCR summer creator campaign",
        "client_id": client_id,
        "brand_id": brand_id,
        "project_id": project_id,
        "campaign_type": "influencer",
        "objective": "Introduce the seasonal menu to local audiences.",
        "start_date": "2027-01-05",
        "end_date": "2027-02-15",
    }

    hidden_before_membership = await client.get(
        "/api/v1/campaigns",
        headers=employee_headers,
    )
    assert hidden_before_membership.status_code == 200
    assert hidden_before_membership.json() == []

    created_campaign = await client.post(
        "/api/v1/campaigns",
        headers=manager_headers,
        json=campaign_payload,
    )
    assert created_campaign.status_code == 201
    campaign = created_campaign.json()
    campaign_id = campaign["id"]
    assert campaign["client_name"] == "Chaayos"
    assert campaign["brand_name"] == "Chaayos"
    assert campaign["project_name"] == "Chaayos creator campaign"
    assert campaign["status"] == "draft"

    added_member = await client.post(
        f"/api/v1/projects/{project_id}/members",
        headers=manager_headers,
        json={"user_id": str(ids["employee"]), "role": "member"},
    )
    assert added_member.status_code == 201

    visible_campaigns = await client.get(
        "/api/v1/campaigns",
        headers=employee_headers,
    )
    assert visible_campaigns.status_code == 200
    assert [item["id"] for item in visible_campaigns.json()] == [campaign_id]

    visible_clients = await client.get("/api/v1/clients", headers=employee_headers)
    assert visible_clients.status_code == 200
    assert [item["id"] for item in visible_clients.json()] == [client_id]

    visible_campaign = await client.get(
        f"/api/v1/campaigns/{campaign_id}",
        headers=employee_headers,
    )
    assert visible_campaign.status_code == 200

    outsider_campaign = await client.get(
        f"/api/v1/campaigns/{campaign_id}",
        headers=outsider_headers,
    )
    assert outsider_campaign.status_code == 404

    changed = await client.patch(
        f"/api/v1/campaigns/{campaign_id}",
        headers=manager_headers,
        json={"status": "active"},
    )
    assert changed.status_code == 200
    assert changed.json()["status"] == "active"

    activity = await client.get(
        f"/api/v1/projects/{project_id}/activity",
        headers=employee_headers,
    )
    assert activity.status_code == 200
    assert activity.json()[0]["event_type"] == "campaign.status_changed"
    assert activity.json()[0]["details"]["status_from"] == "draft"
    assert activity.json()[0]["details"]["status_to"] == "active"
    assert activity.json()[1]["event_type"] == "project.member_added"
    assert activity.json()[2]["event_type"] == "campaign.created"


@pytest.mark.asyncio
async def test_campaign_rejects_mismatched_brand_and_invalid_dates(marketing_client):
    client = marketing_client["client"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")

    first_client = await client.post(
        "/api/v1/clients",
        headers=manager_headers,
        json={"name": "Client One"},
    )
    second_client = await client.post(
        "/api/v1/clients",
        headers=manager_headers,
        json={"name": "Client Two"},
    )
    assert first_client.status_code == 201
    assert second_client.status_code == 201

    brand = await client.post(
        f"/api/v1/clients/{first_client.json()['id']}/brands",
        headers=manager_headers,
        json={"name": "Brand One"},
    )
    project = await client.post(
        "/api/v1/projects",
        headers=manager_headers,
        json={"name": "Client Two project"},
    )
    assert brand.status_code == 201
    assert project.status_code == 201

    mismatch = await client.post(
        "/api/v1/campaigns",
        headers=manager_headers,
        json={
            "name": "Invalid brand linkage",
            "client_id": second_client.json()["id"],
            "brand_id": brand.json()["id"],
            "project_id": project.json()["id"],
            "campaign_type": "ugc",
        },
    )
    assert mismatch.status_code == 422

    invalid_dates = await client.post(
        "/api/v1/campaigns",
        headers=manager_headers,
        json={
            "name": "Invalid date range",
            "client_id": second_client.json()["id"],
            "project_id": project.json()["id"],
            "campaign_type": "ugc",
            "start_date": "2027-03-01",
            "end_date": "2027-02-01",
        },
    )
    assert invalid_dates.status_code == 422


@pytest.mark.asyncio
async def test_employees_cannot_create_clients_or_campaigns(marketing_client):
    client = marketing_client["client"]
    employee_headers = await login(client, "employee@daurcomm.test", "Employee-password-123")

    created_client = await client.post(
        "/api/v1/clients",
        headers=employee_headers,
        json={"name": "Restricted client"},
    )
    assert created_client.status_code == 403

    created_campaign = await client.post(
        "/api/v1/campaigns",
        headers=employee_headers,
        json={
            "name": "Restricted campaign",
            "client_id": str(uuid.uuid4()),
            "project_id": str(uuid.uuid4()),
            "campaign_type": "influencer",
        },
    )
    assert created_campaign.status_code == 403


@pytest.mark.asyncio
async def test_manager_cannot_create_campaign_in_unshared_project(marketing_client):
    client = marketing_client["client"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    admin_headers = await login(client, "admin@daurcomm.test", "Admin-password-123")

    account = await client.post(
        "/api/v1/clients",
        headers=manager_headers,
        json={"name": "Restricted account"},
    )
    project = await client.post(
        "/api/v1/projects",
        headers=admin_headers,
        json={"name": "Admin-only project"},
    )
    assert account.status_code == 201
    assert project.status_code == 201

    denied = await client.post(
        "/api/v1/campaigns",
        headers=manager_headers,
        json={
            "name": "Cannot cross project boundary",
            "client_id": account.json()["id"],
            "project_id": project.json()["id"],
            "campaign_type": "pr",
        },
    )
    assert denied.status_code == 404


@pytest.mark.asyncio
async def test_client_contacts_preferences_primary_contact_and_visibility(marketing_client):
    client = marketing_client["client"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    employee_headers = await login(client, "employee@daurcomm.test", "Employee-password-123")
    outsider_headers = await login(client, "outsider@daurcomm.test", "Outsider-password-123")

    account = await client.post(
        "/api/v1/clients",
        headers=manager_headers,
        json={"name": "Contact access account"},
    )
    project = await client.post(
        "/api/v1/projects",
        headers=manager_headers,
        json={"name": "Contact access project"},
    )
    assert account.status_code == 201
    assert project.status_code == 201
    client_id = account.json()["id"]
    project_id = project.json()["id"]

    campaign = await client.post(
        "/api/v1/campaigns",
        headers=manager_headers,
        json={
            "name": "Contact access campaign",
            "client_id": client_id,
            "project_id": project_id,
            "campaign_type": "influencer",
        },
    )
    assert campaign.status_code == 201

    first = await client.post(
        f"/api/v1/clients/{client_id}/contacts",
        headers=manager_headers,
        json={
            "name": "Maya Rao",
            "job_title": "Brand Manager",
            "email": "MAYA@EXAMPLE.COM",
            "preferred_channel": "email",
            "preferred_language": "English",
            "is_primary": True,
        },
    )
    assert first.status_code == 201
    assert first.json()["email"] == "maya@example.com"
    assert first.json()["is_primary"] is True

    second = await client.post(
        f"/api/v1/clients/{client_id}/contacts",
        headers=manager_headers,
        json={
            "name": "Arjun Mehta",
            "phone": "+91 90000 00000",
            "preferred_channel": "whatsapp",
            "is_primary": True,
        },
    )
    assert second.status_code == 201
    assert second.json()["is_primary"] is True

    manager_contacts = await client.get(
        f"/api/v1/clients/{client_id}/contacts",
        headers=manager_headers,
    )
    assert manager_contacts.status_code == 200
    assert len(manager_contacts.json()) == 2
    by_id = {item["id"]: item for item in manager_contacts.json()}
    assert by_id[first.json()["id"]]["is_primary"] is False
    assert by_id[second.json()["id"]]["is_primary"] is True

    added_member = await client.post(
        f"/api/v1/projects/{project_id}/members",
        headers=manager_headers,
        json={"user_id": str(marketing_client["ids"]["employee"]), "role": "member"},
    )
    assert added_member.status_code == 201

    employee_contacts = await client.get(
        f"/api/v1/clients/{client_id}/contacts",
        headers=employee_headers,
    )
    assert employee_contacts.status_code == 200
    assert len(employee_contacts.json()) == 2

    hidden_contacts = await client.get(
        f"/api/v1/clients/{client_id}/contacts",
        headers=outsider_headers,
    )
    assert hidden_contacts.status_code == 404

    deactivated = await client.patch(
        f"/api/v1/clients/contacts/{second.json()['id']}",
        headers=manager_headers,
        json={"is_active": False},
    )
    assert deactivated.status_code == 200
    assert deactivated.json()["is_active"] is False
    assert deactivated.json()["is_primary"] is False

    active_contacts = await client.get(
        f"/api/v1/clients/{client_id}/contacts",
        headers=employee_headers,
    )
    assert active_contacts.status_code == 200
    assert [item["id"] for item in active_contacts.json()] == [first.json()["id"]]

    forbidden_inactive = await client.get(
        f"/api/v1/clients/{client_id}/contacts?include_inactive=true",
        headers=employee_headers,
    )
    assert forbidden_inactive.status_code == 403

    all_contacts = await client.get(
        f"/api/v1/clients/{client_id}/contacts?include_inactive=true",
        headers=manager_headers,
    )
    assert all_contacts.status_code == 200
    assert len(all_contacts.json()) == 2


@pytest.mark.asyncio
async def test_client_contact_validation_and_employee_write_restrictions(marketing_client):
    client = marketing_client["client"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    employee_headers = await login(client, "employee@daurcomm.test", "Employee-password-123")

    account = await client.post(
        "/api/v1/clients",
        headers=manager_headers,
        json={"name": "Contact validation account"},
    )
    assert account.status_code == 201
    client_id = account.json()["id"]

    invalid_email = await client.post(
        f"/api/v1/clients/{client_id}/contacts",
        headers=manager_headers,
        json={"name": "Invalid Email", "email": "not-an-email"},
    )
    assert invalid_email.status_code == 422

    no_method = await client.post(
        f"/api/v1/clients/{client_id}/contacts",
        headers=manager_headers,
        json={"name": "No Contact Method"},
    )
    assert no_method.status_code == 422

    missing_channel_value = await client.post(
        f"/api/v1/clients/{client_id}/contacts",
        headers=manager_headers,
        json={"name": "Missing Email", "phone": "+91 90000 00000", "preferred_channel": "email"},
    )
    assert missing_channel_value.status_code == 422

    employee_create = await client.post(
        f"/api/v1/clients/{client_id}/contacts",
        headers=employee_headers,
        json={"name": "Employee Attempt", "email": "employee@example.com"},
    )
    assert employee_create.status_code == 403


@pytest.mark.asyncio
async def test_campaign_metric_versions_source_provenance_and_project_access(marketing_client):
    client = marketing_client["client"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    employee_headers = await login(client, "employee@daurcomm.test", "Employee-password-123")
    outsider_headers = await login(client, "outsider@daurcomm.test", "Outsider-password-123")

    account = await client.post(
        "/api/v1/clients",
        headers=manager_headers,
        json={"name": "Metric provenance account"},
    )
    project = await client.post(
        "/api/v1/projects",
        headers=manager_headers,
        json={"name": "Metric provenance project"},
    )
    assert account.status_code == 201
    assert project.status_code == 201
    client_id = account.json()["id"]
    project_id = project.json()["id"]

    campaign = await client.post(
        "/api/v1/campaigns",
        headers=manager_headers,
        json={
            "name": "Metric provenance campaign",
            "client_id": client_id,
            "project_id": project_id,
            "campaign_type": "influencer",
        },
    )
    assert campaign.status_code == 201
    campaign_id = campaign.json()["id"]

    definition_v1 = await client.post(
        "/api/v1/metric-definitions",
        headers=manager_headers,
        json={
            "code": "engagement_rate",
            "name": "Engagement rate",
            "platform": "Instagram",
            "unit": "%",
            "definition_notes": "Interactions divided by reach, multiplied by 100.",
        },
    )
    assert definition_v1.status_code == 201
    assert definition_v1.json()["version"] == 1
    assert definition_v1.json()["platform"] == "Instagram"

    definition_v2 = await client.post(
        "/api/v1/metric-definitions",
        headers=manager_headers,
        json={
            "code": "engagement_rate",
            "name": "Engagement rate by impressions",
            "platform": "Instagram",
            "unit": "%",
            "definition_notes": "Interactions divided by impressions, multiplied by 100.",
        },
    )
    assert definition_v2.status_code == 201
    assert definition_v2.json()["version"] == 2

    added_member = await client.post(
        f"/api/v1/projects/{project_id}/members",
        headers=manager_headers,
        json={"user_id": str(marketing_client["ids"]["employee"]), "role": "member"},
    )
    assert added_member.status_code == 201

    forbidden_definition = await client.post(
        "/api/v1/metric-definitions",
        headers=employee_headers,
        json={
            "code": "reach",
            "name": "Reach",
            "platform": "Instagram",
            "unit": "accounts",
            "definition_notes": "Unique accounts reached.",
        },
    )
    assert forbidden_definition.status_code == 403

    forbidden_observation = await client.post(
        f"/api/v1/campaigns/{campaign_id}/metric-observations",
        headers=employee_headers,
        json={
            "metric_definition_id": definition_v1.json()["id"],
            "value": "1200",
            "period_start": "2026-12-01",
            "period_end": "2026-12-07",
            "source_name": "Instagram Insights",
            "source_reference": "synthetic-export-001",
        },
    )
    assert forbidden_observation.status_code == 403

    observation = await client.post(
        f"/api/v1/campaigns/{campaign_id}/metric-observations",
        headers=manager_headers,
        json={
            "metric_definition_id": definition_v1.json()["id"],
            "value": "4.275",
            "period_start": "2026-12-01",
            "period_end": "2026-12-07",
            "source_name": "Instagram Insights",
            "source_reference": "synthetic-export-001",
            "source_snapshot_on": "2026-12-08",
            "attribution_notes": "Synthetic test data. Reach denominator from the same export.",
        },
    )
    assert observation.status_code == 201
    assert observation.json()["definition"]["version"] == 1
    assert observation.json()["definition"]["unit"] == "%"
    assert observation.json()["value"] == "4.2750"
    assert observation.json()["source_reference"] == "synthetic-export-001"

    latest_observation = await client.post(
        f"/api/v1/campaigns/{campaign_id}/metric-observations",
        headers=manager_headers,
        json={
            "metric_definition_id": definition_v2.json()["id"],
            "value": "3.9",
            "period_start": "2026-12-08",
            "period_end": "2026-12-14",
            "source_name": "Instagram Insights",
            "source_reference": "synthetic-export-002",
        },
    )
    assert latest_observation.status_code == 201
    assert latest_observation.json()["definition"]["version"] == 2

    observations = await client.get(
        f"/api/v1/campaigns/{campaign_id}/metric-observations",
        headers=employee_headers,
    )
    assert observations.status_code == 200
    assert [item["definition"]["version"] for item in observations.json()] == [2, 1]

    hidden_observations = await client.get(
        f"/api/v1/campaigns/{campaign_id}/metric-observations",
        headers=outsider_headers,
    )
    assert hidden_observations.status_code == 404

    invalid_period = await client.post(
        f"/api/v1/campaigns/{campaign_id}/metric-observations",
        headers=manager_headers,
        json={
            "metric_definition_id": definition_v1.json()["id"],
            "value": "10",
            "period_start": "2026-12-20",
            "period_end": "2026-12-19",
            "source_name": "Synthetic source",
            "source_reference": "synthetic-invalid-period",
        },
    )
    assert invalid_period.status_code == 422

import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from daurcomm_api.db import get_session
from daurcomm_api.main import create_app
from daurcomm_api.models import Base, Organization, User, UserRole
from daurcomm_api.security import hash_password


@pytest.fixture
async def finance_client():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    factory = async_sessionmaker(engine, expire_on_commit=False)

    organization_id = uuid.uuid4()
    ids = {
        "manager": uuid.uuid4(),
        "employee": uuid.uuid4(),
        "outsider": uuid.uuid4(),
    }
    async with factory() as session:
        session.add(Organization(id=organization_id, name="DaurComm", slug="daurcomm"))
        session.add_all(
            [
                User(
                    id=ids["manager"],
                    organization_id=organization_id,
                    email="manager@daurcomm.test",
                    full_name="Finance Manager",
                    password_hash=hash_password("Manager-password-123"),
                    role=UserRole.MANAGER,
                ),
                User(
                    id=ids["employee"],
                    organization_id=organization_id,
                    email="employee@daurcomm.test",
                    full_name="Campaign Employee",
                    password_hash=hash_password("Employee-password-123"),
                    role=UserRole.EMPLOYEE,
                ),
                User(
                    id=ids["outsider"],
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
        yield {"client": client, "ids": ids}

    application.dependency_overrides.clear()
    await engine.dispose()


async def login(client: AsyncClient, email: str, password: str) -> dict[str, str]:
    response = await client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


async def prepare_campaign(
    client: AsyncClient,
    headers: dict[str, str],
    *,
    budget: str | None = "1000.00",
    currency: str | None = "INR",
) -> tuple[str, str]:
    account = await client.post(
        "/api/v1/clients",
        headers=headers,
        json={"name": "Finance Client"},
    )
    assert account.status_code == 201
    project = await client.post(
        "/api/v1/projects",
        headers=headers,
        json={"name": "Finance Project"},
    )
    assert project.status_code == 201
    payload = {
        "name": "Finance Campaign",
        "client_id": account.json()["id"],
        "project_id": project.json()["id"],
        "campaign_type": "influencer",
        "budget_amount": budget,
        "budget_currency": currency,
        "start_date": "2027-01-10",
        "end_date": "2027-02-10",
    }
    campaign = await client.post("/api/v1/campaigns", headers=headers, json=payload)
    assert campaign.status_code == 201
    return campaign.json()["id"], project.json()["id"]


@pytest.mark.asyncio
async def test_campaign_budget_cost_credits_and_remaining_amount(finance_client):
    client = finance_client["client"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    campaign_id, _ = await prepare_campaign(client, manager_headers)

    campaign = await client.get(f"/api/v1/campaigns/{campaign_id}", headers=manager_headers)
    assert campaign.status_code == 200
    assert campaign.json()["budget_amount"] == "1000.00"
    assert campaign.json()["budget_currency"] == "INR"
    assert campaign.json()["end_date"] == "2027-02-10"

    charge = await client.post(
        f"/api/v1/campaigns/{campaign_id}/costs",
        headers=manager_headers,
        json={
            "entry_type": "charge",
            "category": "creator_fee",
            "amount": "250.00",
            "currency": "INR",
            "description": "Creator fee for the first reel.",
            "source_reference": "INV-001",
            "incurred_on": "2027-01-12",
        },
    )
    assert charge.status_code == 201
    assert charge.json()["created_by_name"] == "Finance Manager"

    credit = await client.post(
        f"/api/v1/campaigns/{campaign_id}/costs",
        headers=manager_headers,
        json={
            "entry_type": "credit",
            "category": "creator_fee_adjustment",
            "amount": "25.00",
            "currency": "INR",
            "description": "Fee correction.",
            "source_reference": "CN-001",
            "incurred_on": "2027-01-14",
        },
    )
    assert credit.status_code == 201

    summary = await client.get(
        f"/api/v1/campaigns/{campaign_id}/financial-summary",
        headers=manager_headers,
    )
    assert summary.status_code == 200
    assert summary.json() == {
        "campaign_id": campaign_id,
        "budget_amount": "1000.00",
        "currency": "INR",
        "total_charges": "250.00",
        "total_credits": "25.00",
        "net_spend": "225.00",
        "remaining_budget": "775.00",
        "entry_count": 2,
    }

    listed = await client.get(
        f"/api/v1/campaigns/{campaign_id}/costs",
        headers=manager_headers,
    )
    assert listed.status_code == 200
    assert len(listed.json()) == 2
    assert listed.json()[0]["source_reference"] == "CN-001"


@pytest.mark.asyncio
async def test_campaign_currency_is_consistent_and_locked_after_costs(finance_client):
    client = finance_client["client"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    campaign_id, _ = await prepare_campaign(client, manager_headers)

    wrong_currency = await client.post(
        f"/api/v1/campaigns/{campaign_id}/costs",
        headers=manager_headers,
        json={
            "entry_type": "charge",
            "category": "production",
            "amount": "100.00",
            "currency": "USD",
            "incurred_on": "2027-01-12",
        },
    )
    assert wrong_currency.status_code == 422

    accepted = await client.post(
        f"/api/v1/campaigns/{campaign_id}/costs",
        headers=manager_headers,
        json={
            "entry_type": "charge",
            "category": "production",
            "amount": "100.00",
            "currency": "INR",
            "incurred_on": "2027-01-12",
        },
    )
    assert accepted.status_code == 201

    change_currency = await client.patch(
        f"/api/v1/campaigns/{campaign_id}",
        headers=manager_headers,
        json={"budget_currency": "USD"},
    )
    assert change_currency.status_code == 409


@pytest.mark.asyncio
async def test_first_cost_sets_campaign_currency_when_budget_is_not_set(finance_client):
    client = finance_client["client"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    campaign_id, _ = await prepare_campaign(
        client,
        manager_headers,
        budget=None,
        currency=None,
    )

    first_cost = await client.post(
        f"/api/v1/campaigns/{campaign_id}/costs",
        headers=manager_headers,
        json={
            "entry_type": "charge",
            "category": "travel",
            "amount": "50.50",
            "currency": "USD",
            "incurred_on": "2027-01-12",
        },
    )
    assert first_cost.status_code == 201

    summary = await client.get(
        f"/api/v1/campaigns/{campaign_id}/financial-summary",
        headers=manager_headers,
    )
    assert summary.json()["currency"] == "USD"
    assert summary.json()["net_spend"] == "50.50"
    assert summary.json()["remaining_budget"] is None


@pytest.mark.asyncio
async def test_finance_records_require_project_management_access(finance_client):
    client = finance_client["client"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")
    employee_headers = await login(client, "employee@daurcomm.test", "Employee-password-123")
    outsider_headers = await login(client, "outsider@daurcomm.test", "Outsider-password-123")
    campaign_id, project_id = await prepare_campaign(client, manager_headers)
    membership = await client.post(
        f"/api/v1/projects/{project_id}/members",
        headers=manager_headers,
        json={"user_id": str(finance_client["ids"]["employee"]), "role": "member"},
    )
    assert membership.status_code == 201

    denied_write = await client.post(
        f"/api/v1/campaigns/{campaign_id}/costs",
        headers=employee_headers,
        json={
            "entry_type": "charge",
            "category": "production",
            "amount": "25.00",
            "currency": "INR",
            "incurred_on": "2027-01-12",
        },
    )
    assert denied_write.status_code == 403

    denied_read = await client.get(
        f"/api/v1/campaigns/{campaign_id}/financial-summary",
        headers=outsider_headers,
    )
    assert denied_read.status_code == 404


@pytest.mark.asyncio
async def test_budget_requires_currency_and_cost_amount_is_positive(finance_client):
    client = finance_client["client"]
    manager_headers = await login(client, "manager@daurcomm.test", "Manager-password-123")

    account = await client.post(
        "/api/v1/clients",
        headers=manager_headers,
        json={"name": "Invalid Finance Client"},
    )
    project = await client.post(
        "/api/v1/projects",
        headers=manager_headers,
        json={"name": "Invalid Finance Project"},
    )
    assert account.status_code == 201
    assert project.status_code == 201

    invalid_budget = await client.post(
        "/api/v1/campaigns",
        headers=manager_headers,
        json={
            "name": "Budget without currency",
            "client_id": account.json()["id"],
            "project_id": project.json()["id"],
            "campaign_type": "ugc",
            "budget_amount": "500.00",
        },
    )
    assert invalid_budget.status_code == 422

    campaign_id, _ = await prepare_campaign(client, manager_headers)
    zero_cost = await client.post(
        f"/api/v1/campaigns/{campaign_id}/costs",
        headers=manager_headers,
        json={
            "entry_type": "charge",
            "category": "production",
            "amount": "0.00",
            "currency": "INR",
            "incurred_on": "2027-01-12",
        },
    )
    assert zero_cost.status_code == 422

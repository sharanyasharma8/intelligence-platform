# DaurComm Intelligence Platform

An internal operating system for DaurComm's campaign lifecycle, connecting employee operations, client and brand workspaces, document intelligence, controlled communication, historical creator research and performance reporting.

## End goal

Deliver one secure, usable pilot that lets a small authorised DaurComm team manage a campaign from brief intake through employee execution, historical creator research and performance reporting.

The platform connects:
- Employee workspaces, projects, tasks, permissions and scheduling.
- Client, brand and campaign workspaces.
- Document intake, structured brief verification and controlled communication.
- Historical campaign and creator intelligence with source provenance.
- DaurComm's own content planning and reporting.

This is an integrated operations system, not a generic HRMS or a collection of disconnected dashboards.

## Product and architecture decisions

- [Product brief and definition of done](docs/product/product-brief.md)
- [Platform architecture and business impact blueprint](docs/platform-blueprint.md)
- [Target system architecture](docs/architecture/target-architecture.md)
- [Domain model direction](docs/architecture/domain-model.md)
- [Foundation review](docs/architecture/foundation-review.md)
- [Delivery roadmap and milestone exit criteria](docs/development/roadmap.md)
- [Security and data handling](docs/security/data-handling.md)
- [Akamai deployment and cost guardrails](docs/architecture/akamai-deployment.md)
- [ADR: modular monolith](docs/architecture/decisions/0001-modular-monolith.md)

## Technology baseline

| Area | Technology |
|---|---|
| Web | React, TypeScript, Vite, React Router, TanStack Query |
| API | Python, FastAPI, Pydantic |
| Database | PostgreSQL |
| Semantic retrieval | pgvector when required by the intelligence milestone |
| Background jobs | Valkey + RQ when asynchronous workflows are introduced |
| Data and ML | Python, Pandas, scikit-learn |
| Document processing | Open-source parsers and OCR |
| Local AI | Pluggable open-weight models; no paid AI API dependency |
| Local environment | Docker Compose |
| Cloud direction | Akamai Cloud only with verified zero-out-of-pocket funding |

The architecture is a modular monolith. Do not introduce microservices, Kubernetes, Kafka or a separate vector database without measured need.

## Expected operating impact

The planning model estimates **5.75 hours of recoverable repetitive effort per campaign** across brief handling, follow-ups, creator research, coordination, deliverable tracking and reporting. At 20 campaigns per month, that is an illustrative 115 hours of capacity per month (about 0.72 of a 160-hour work month). These are assumptions for pilot validation, not measured DaurComm savings. The blueprint documents the calculations, cost assumptions and measurement method.

The proposed adoption path starts with 8–12 internal users and 3–5 client workspaces, then expands only after the pilot is proven. These are planning cohorts, not claims about DaurComm's actual headcount or client count.

## Current implementation

The `foundation/application-shell` branch contains the application shell, FastAPI health endpoints, local PostgreSQL, Docker Compose, CI and product/architecture documentation.

The `feature/identity-project-workspace` branch builds the first operational milestone on top of that foundation:
- Organisation and employee identity models.
- Password hashing, short-lived JWT authentication and first-administrator bootstrap.
- Organisation-scoped sign-in and first-login password-change enforcement.
- Employee account creation, deactivation and reactivation.
- Project, membership, task and multi-assignee persistence.
- Permission-scoped project activity timeline for project changes, member additions, task changes, status transitions and assignment updates.
- Backend permission checks for project and task operations.
- Employee, project and team workspace screens.

These features are under active validation in draft PRs and are not merged into `main` yet. The milestone is not complete until backend, frontend and Docker integration checks pass and the complete role/permission flows are covered.

Not implemented yet: client/brand/campaign records, document intelligence, email/calendar integrations, background workers, historical creator intelligence and reporting. These remain explicit roadmap milestones.

## Local development

### Prerequisites

- Docker and Docker Compose plugin
- Node.js 20+ for running the frontend outside Docker
- Python 3.11+ for running the backend outside Docker

### Start the local stack

```bash
cp .env.example .env
docker compose up --build -d
```

Services:
- Web application: http://localhost:8080
- API documentation: http://localhost:8000/docs
- Liveness: http://localhost:8000/api/v1/health/live
- Readiness: http://localhost:8000/api/v1/health/ready
- PostgreSQL: localhost:5432

The Compose migration service applies Alembic migrations before the API starts.

### Create the first administrator

With the database and stack running:

```bash
docker compose run --rm api python -m daurcomm_api.cli create-admin --email admin@daurcomm.com --name "DaurComm Admin"
```

The password is prompted without echoing it. Do not pass passwords as command-line arguments or commit them. The default organisation identifier for sign-in is `daurcomm`.

### Run the frontend separately

```bash
cd frontend
npm install
npm run dev
```

Vite proxies `/api` requests to `http://localhost:8000`.

### Run backend checks

```bash
cd backend
python -m venv .venv
pip install -e ".[dev]"
ruff check src tests migrations
pytest
```

The readiness endpoint requires PostgreSQL. The liveness endpoint only checks the API process.

## Data and security

This repository must contain code and synthetic fixtures only. Make it private before adding any DaurComm documents, employee information, creator contact details, OAuth credentials or historical campaign data.

No business metrics should be invented. Synthetic demonstration data must be labelled clearly. The current browser prototype uses tab-scoped access-token storage; replace it with an HttpOnly, CSRF-protected session before production deployment. Login rate limiting and security review are also required before production.

## Zero-cost development and Akamai

The default environment runs locally with open-source software. No paid AI API is required. Akamai infrastructure is part of the target deployment design, but cloud compute and storage can incur charges. No cloud resources are provisioned automatically. Live deployment requires verified credits or separately authorised funding that covers all costs.

## Ownership and licensing

No open-source licence has been selected. Until one is added, all rights remain with the repository owner. Third-party dependencies retain their own licences.

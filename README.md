# DaurComm Intelligence Platform

An internal operations and marketing-intelligence platform for DaurComm.

## End goal

Deliver a secure, usable pilot that lets a small DaurComm team manage an authorised campaign from brief intake through employee execution, creator recommendations and performance reporting.

The platform connects:
- Employee workspaces, projects, tasks, permissions and meeting scheduling.
- Client, brand and campaign workspaces.
- Document ingestion, brief completeness checks and controlled communication automation.
- Five-year historical campaign and creator intelligence.
- DaurComm's own content planning and reporting.

The product is one integrated application, not a generic HRMS or a set of disconnected dashboards.

## Product and architecture decisions

- [Product brief and definition of done](docs/product/product-brief.md)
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
| Web | React, TypeScript, Vite |
| API | Python, FastAPI, Pydantic |
| Database | PostgreSQL |
| Semantic retrieval | pgvector when the intelligence milestone requires it |
| Background jobs | Valkey + RQ when asynchronous workflows are introduced |
| Data and ML | Python, Pandas, scikit-learn |
| Document processing | Open-source parsers and OCR |
| Local AI | Pluggable open-weight models; no paid AI API dependency |
| Local environment | Docker Compose |
| Cloud direction | Akamai Cloud, only with verified zero-out-of-pocket funding |
| Infrastructure as code | Terraform and the Linode provider for Akamai Cloud resources |

The initial architecture is a modular monolith. Do not introduce microservices, Kubernetes, Kafka or a separate vector database without measured need.

## Repository status

The current foundation provides:
- A responsive React workspace shell with truthful empty states.
- A FastAPI service with liveness and database-readiness endpoints.
- Local PostgreSQL.
- Dockerfiles for the API and web application.
- Initial CI for backend lint/tests, frontend typecheck/build and container image builds.
- Product, architecture, security and roadmap documentation.

It does not yet provide authentication, business tables, CRUD workflows, migrations, authorisation, background workers, document processing, email/calendar integrations or marketing intelligence. Those are roadmap items, not implemented features.

## Local development

### Prerequisites

- Docker and Docker Compose plugin
- Node.js 20+ for running the frontend outside Docker
- Python 3.11+ for running the backend outside Docker

### Start the local stack

~~~bash
cp .env.example .env
docker compose up --build
~~~

Services:
- Web application: http://localhost:8080
- API documentation: http://localhost:8000/docs
- Liveness: http://localhost:8000/api/v1/health/live
- Readiness: http://localhost:8000/api/v1/health/ready
- PostgreSQL: localhost:5432

The .env.example credentials are for local development only. Never commit a real .env file or company data.

### Run the frontend separately

~~~bash
cd frontend
npm install
npm run dev
~~~

Vite proxies /api requests to http://localhost:8000.

### Run backend checks

~~~bash
cd backend
python -m venv .venv
pip install -e ".[dev]"
ruff check src tests
pytest
~~~

The readiness endpoint requires PostgreSQL. The liveness endpoint only checks the API process.

## Data and security

This repository must contain code and synthetic fixtures only. Make the repository private before adding any DaurComm documents, employee information, creator contact details, OAuth credentials or historical campaign data.

No business metrics should be invented. Any synthetic demonstration data must be labelled clearly.

## Zero-cost development and Akamai

The default environment runs locally with open-source software. No paid AI API is required. Akamai infrastructure is part of the target deployment design, but cloud compute and storage can incur charges. No cloud resources are provisioned automatically. A live Akamai deployment is allowed only if credits or authorised funding cover all costs.

## Ownership and licensing

No open-source licence has been selected. Until one is added, all rights remain with the repository owner. Third-party dependencies retain their own licences.

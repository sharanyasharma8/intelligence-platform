# DaurComm Intelligence Platform

A modular business operations and marketing intelligence platform for DaurComm.

The product is intended to connect employee workspaces, client and campaign operations, document intelligence, communication automation, creator intelligence, social content planning and reporting through one permission-aware application.

## Project principles

- **Evidence before automation:** extracted facts and recommendations retain source references and are reviewable.
- **Secure by default:** client and project access is enforced by the backend, not merely hidden in the UI.
- **Human control:** external actions such as sending consequential emails, publishing content and making commercial commitments require explicit policy and approval.
- **Zero-cost development:** the default development environment uses open-source software and local services. Cloud resources are not provisioned automatically.
- **Modular, not distributed:** start with a modular monolith and background workers. Split services only when an evidenced need emerges.
- **No fabricated business data:** dashboards show empty states until real data is connected. Demonstration fixtures must be clearly labelled.

## Initial technology direction

| Area | Technology |
|---|---|
| Web application | React, TypeScript, Vite |
| API | Python, FastAPI, Pydantic |
| Persistence | PostgreSQL |
| Vector retrieval | pgvector (introduced with the intelligence milestone) |
| Background jobs | Valkey/Redis and RQ (introduced with automation workers) |
| Data and ML | Python, Pandas, scikit-learn |
| Local document/LLM processing | Pluggable open-source tools; no paid API dependency |
| Local environment | Docker Compose |
| Cloud direction | Akamai Cloud, provisioned only with approved funding/credits |
| Infrastructure as code | Terraform with the Linode/Akamai Cloud provider |

## Repository status

This repository begins with the application foundation. Business modules are added incrementally after workflow and data requirements are validated with DaurComm.

The first slice establishes:
- A React application shell with truthful empty states.
- A FastAPI service with liveness and readiness endpoints.
- Local PostgreSQL and Valkey services.
- Docker-based local orchestration.
- Initial CI checks and architecture/security documentation.

No DaurComm business records, credentials, client documents or employee information belong in this repository.

## Local development

### Prerequisites

- Docker and Docker Compose plugin
- Node.js 20 or newer (for frontend development outside Docker)
- Python 3.11 or newer (for backend development outside Docker)

### Start the full local stack

```bash
cp .env.example .env
docker compose up --build
```

Services:

- Web application: http://localhost:8080
- API documentation: http://localhost:8000/docs
- Liveness: http://localhost:8000/api/v1/health/live
- Readiness: http://localhost:8000/api/v1/health/ready
- PostgreSQL: localhost:5432
- Valkey: localhost:6379

The local credentials in `.env.example` are for local development only. Replace them before any shared deployment. Never commit a real `.env` file.

### Run the frontend development server

```bash
cd frontend
npm install
npm run dev
```

The Vite development server proxies `/api` requests to the local FastAPI service on port 8000.

### Run the backend tests

```bash
cd backend
python -m venv .venv
# Activate the virtual environment, then:
pip install -e ".[dev]"
pytest
```

The readiness check requires a reachable PostgreSQL database. The liveness check does not.

## Configuration

Copy `.env.example` to `.env`. Configuration is read by the API from environment variables. Do not place real credentials in source files, issue descriptions, screenshots or commits.

## Architecture and delivery

- [Architecture overview](docs/architecture/overview.md)
- [Security and data handling](docs/security/data-handling.md)
- [Implementation roadmap](docs/development/roadmap.md)
- [Akamai deployment guardrails](docs/architecture/akamai-deployment.md)
- [Architecture decision: modular monolith](docs/architecture/decisions/0001-modular-monolith.md)

## License and ownership

No open-source license has been selected yet. Until one is added, all rights remain with the repository owner. Third-party dependencies retain their own licenses.

# Architecture overview

## Architectural style

The initial application is a modular monolith with separate background worker processes. The API and workers share domain services and persistence boundaries. Modules communicate through explicit service interfaces and durable domain events.

This avoids premature microservices while retaining clear boundaries for later extraction if scale or ownership requires it.

## Main components

1. **Web application:** React and TypeScript. It renders role-aware workspaces and calls the versioned API.
2. **API:** FastAPI. It handles request validation, authentication, authorisation and application use cases.
3. **Domain modules:** Identity, organisation, clients, projects, campaigns, creators, tasks, documents, communications, scheduling, marketing intelligence, social content and reporting.
4. **Persistence:** PostgreSQL is the source of truth. pgvector is an optional extension for semantic retrieval.
5. **Background processing:** Valkey/Redis and RQ support ingestion, email synchronisation, reporting and scheduled workflows.
6. **Intelligence:** Local model adapters, document parsers, retrieval, ranking and evaluation. Models do not bypass application permission checks.
7. **External integrations:** Provider adapters isolate Gmail/Outlook, Google/Microsoft calendars and permitted social platform APIs.
8. **Infrastructure:** Docker Compose for local development; Akamai Cloud and Terraform are optional deployment targets.

## Request flow

The web application calls a versioned API endpoint. The API authenticates the caller, validates input, checks organisation and resource-level permissions, invokes a domain service and persists the transaction. Long-running work is recorded through a transactional outbox and processed asynchronously.

## Data flow principles

- PostgreSQL is authoritative for business records.
- Original documents are retained separately from extracted data.
- Every extracted fact should retain a source reference and processing status.
- Derived analytics must record their metric definition and source period.
- Model recommendations must retain relevant evidence and model/rule version.
- External side effects must be idempotent and auditable.

## Deployment modes

- **Local:** Docker Compose, local database, local queue and optional local models.
- **Akamai:** Dockerised application on Cloud Compute, Cloud Firewall and optional storage/database services. Cloud deployment is not enabled by default because compute and storage can incur charges.

## Initial implementation status

The repository currently establishes the web shell, API health endpoints and local service composition. Business modules, migrations, authentication, queues and integrations are planned work and must not be represented as implemented until tested.

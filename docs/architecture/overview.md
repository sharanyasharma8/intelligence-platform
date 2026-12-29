# Architecture overview

This file is the entry point for the product and engineering design.

- [Platform architecture and business impact blueprint](../platform-blueprint.md)
- [Product brief and definition of done](../product/product-brief.md)
- [Target system architecture](target-architecture.md)
- [Domain model and data contracts](domain-model.md)
- [Foundation review](foundation-review.md)
- [Delivery roadmap and milestone exit criteria](../development/roadmap.md)
- [Security and data handling](../security/data-handling.md)
- [Akamai deployment and cost guardrails](akamai-deployment.md)
- [ADR 0001: Modular monolith](decisions/0001-modular-monolith.md)

## Current implementation

The repository has two open draft pull requests, with PR #2 stacked on PR #1.

The foundation branch provides the React/TypeScript application shell, FastAPI service, local PostgreSQL and Docker Compose setup, health/readiness endpoints, CI and initial architecture documentation.

The employee-workspace branch adds:
- Organisation and employee identity models, Argon2 password hashing and organisation-scoped sign-in.
- Administrator bootstrap and employee account creation, deactivation and reactivation.
- First-login password-change enforcement and per-user token-version revocation.
- PostgreSQL/Alembic persistence for projects, project memberships, tasks and multiple assignees.
- API-side permission checks for the implemented project and task workflows.
- Project-scoped activity events recorded in the same transaction as project, membership and task changes, with a paginated permission-checked history endpoint.
- Route-based employee, project and team workspaces, including a recent-activity timeline.
- Backend tests, frontend typecheck/build and Docker Compose integration checks.

The employee-workspace implementation is the first operational vertical slice. It is not the completed campaign platform. The current UI token storage and remaining security/test gaps are documented in the draft PR and README.

## Planned capabilities

Client, brand and campaign records; deliverable approvals and campaign cost tracking; document storage and OCR/VLM extraction; historical data ingestion; mail and calendar provider integrations; durable background workers; historical creator search and recommendation; DaurComm's own content calendar; and campaign reporting are planned milestones, not shipped features.

The [platform blueprint](../platform-blueprint.md) describes the target state, the intended employee and client workflows, and the illustrative business-impact model. Its projected savings and adoption numbers are planning assumptions, not measured outcomes or verified DaurComm headcount.

## Architecture rule

Implement the agreed end-to-end campaign workflow in vertical slices. The API owns business rules and permissions; PostgreSQL owns business records; workers own long-running and retryable jobs; AI produces reviewable candidate information and evidence-backed recommendations. No module may bypass the access-control layer.

The local Docker stack is the default zero-cost development environment. Akamai deployment is optional and conditional on verified funding/credits. Infrastructure provisioning is never run automatically.

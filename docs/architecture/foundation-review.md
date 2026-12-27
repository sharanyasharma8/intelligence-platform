# Foundation review

Review date: 2026-12-27  
Reviewed branch: foundation/application-shell  
Pull request: #1

## Verified status

- The current foundation pull request contains 38 changed files.
- The original backend Ruff/Pytest checks and frontend TypeScript/Vite build passed.
- A later run also passed backend checks, frontend checks, Compose configuration validation and separate API/web image builds.
- The backend test suite currently contains one liveness test.
- The latest workflow has been expanded to start the full Docker Compose stack and verify API/database readiness and web availability. Its result must be checked on the latest branch head before calling runtime validation complete.
- The pull request remains a draft.
- Authentication, business tables, migrations, business CRUD, project permissions, document processing and integrations remain unimplemented.

## What is useful and should be retained

- React/TypeScript and FastAPI are suitable starting technologies.
- PostgreSQL is a good source of truth for the connected business domains.
- Docker Compose provides a zero-cost local development environment.
- The empty states avoid inventing DaurComm business metrics.
- Initial security and Akamai cost guardrails are sound.
- A modular monolith is the right initial deployment shape.

## Findings and corrections

### P1: Frontend shell is a preview, not a complete frontend architecture

The current UI is still contained in one large App.tsx and uses component state to switch views. It does not yet provide stable URLs, deep links, route boundaries or testable feature modules.

Required next correction:
- Add React Router.
- Split the application shell, navigation, page layouts and feature pages.
- Generate or share typed API contracts from OpenAPI.
- Add Vitest/React Testing Library and Playwright coverage.
- Keep empty states until real API data is connected.

### P1: Backend is only a health-check foundation

There are no business models, migrations, authentication, authorisation policies, service boundaries or CRUD endpoints yet.

Required next correction:
- Add Alembic before the first business tables.
- Define domain boundaries and application service patterns.
- Implement authentication and project-level authorisation before exposing client data.
- Add PostgreSQL integration tests and permission tests.

### P1: Unused queue dependency was premature

Valkey was initially started by Compose and the API waited for it, although no queue or worker used it.

Correction applied:
- Removed Valkey from the default foundation stack.
- Keep queue technology in the target architecture.
- Introduce Valkey, RQ and a worker together with the first real asynchronous use case.

### P1: Health status label needed a readiness check

The UI originally called the liveness route but displayed a generic connected state. Liveness confirms the API process responds; it does not prove the database is ready.

Correction applied:
- The UI now calls the database-backed readiness route for its dependency-ready indicator.
- Keep liveness for process/orchestrator checks.

### P2: CI needed container/runtime coverage

The original workflow checked backend lint/tests and frontend build only.

Correction applied:
- Added Docker Compose configuration validation and API/web image builds.
- Expanded the latest workflow to start the complete Compose stack and poll API/database readiness and web availability.
- Confirm the latest run's conclusion before declaring runtime validation complete.

### P2: Dependency and release reproducibility

The frontend has no committed lockfile and CI uses npm install. Python dependencies are bounded by version ranges but not locked.

Required next correction:
- Generate and commit the frontend package lock.
- Use npm ci in CI and container builds.
- Add a Python lock/constraints strategy when the dependency set stabilises.
- Pin container images more tightly for deployment builds.

### P2: Akamai integration is currently a safe placeholder

The Terraform file declares the Linode provider but provisions no infrastructure. This is correct under a zero-spend rule, but it is not an Akamai deployment.

Required next correction:
- Validate provider configuration and Terraform formatting in CI without applying.
- Keep paid resources out of default plans.
- Add deployment modules only after account credits or funding are verified.

## Review conclusion

The foundation is a useful scaffold. The original CI passed; the later CI also passed image builds. Full-stack Compose runtime validation is pending the latest workflow result.

Do not add speculative feature screens or ML models next. Follow the approved product roadmap: after Phase 0 workflow/data validation, implement the first complete vertical slice for identity, project access, projects and tasks.

## Repository handling

The repository was observed as public during this review. Keep it free of DaurComm data and credentials. Change visibility to private before any company information, employee records, creator contact data or OAuth credentials are added.

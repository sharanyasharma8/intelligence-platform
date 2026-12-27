# Foundation review

Review date: 2026-12-27  
Reviewed branch: `foundation/application-shell`  
Pull request: #1

## Verified status

- 33 files are included in the foundation change.
- GitHub Actions run #52151940155 completed successfully.
- Backend checks: Ruff lint and Pytest passed.
- Frontend checks: TypeScript check and Vite production build passed.
- The backend test suite currently contains one liveness test.
- The PR is still a draft.
- Docker Compose runtime, container startup and database persistence have not been verified by the CI workflow.

## What is useful and should be retained

- React/TypeScript and FastAPI are suitable starting technologies.
- PostgreSQL is a good source of truth for the connected business domains.
- Docker Compose gives a zero-cost local development environment.
- The empty states avoid inventing DaurComm business metrics.
- The initial security and Akamai cost guardrails are good principles.
- A modular monolith is the right initial deployment shape.

## Findings to address

### P1: Frontend shell is a preview, not a complete frontend architecture

The current UI is contained in one large `App.tsx` and uses component state to switch views. This does not provide stable URLs, deep links, route boundaries or testable feature modules.

Correction:
- Add React Router.
- Split application shell, navigation, page layouts and feature pages.
- Generate or share typed API contracts from OpenAPI.
- Add Vitest/React Testing Library and Playwright coverage.
- Keep empty states until real API data is connected.

### P1: Backend is only a health-check foundation

There are no business models, migrations, authentication, authorisation policies, service boundaries or CRUD endpoints yet.

Correction:
- Add Alembic before the first business tables.
- Define domain boundaries and application service patterns.
- Implement authentication and project-level authorisation before exposing client data.
- Add PostgreSQL integration tests and permission tests.

### P1: Infrastructure includes an unused cache

Valkey is started by Compose and the API waits for it, but no queue or worker uses it yet. This creates an unnecessary startup dependency.

Correction:
- Keep queue technology in the target architecture.
- Introduce Valkey, RQ and a worker together with the first asynchronous use case, not before.
- Until then, the API should depend only on services it actually needs.

### P1: Health status label is too weakly defined

The UI calls the liveness route but displays a generic connected state. Liveness confirms the process responds, not that dependencies are ready.

Correction:
- Use the readiness route for the UI's dependency-ready indicator.
- Keep liveness for orchestrator/process checks.

### P2: CI does not prove the containerised stack works

The current workflow checks backend lint/tests and frontend build, but it does not build Docker images or verify the Compose configuration.

Correction:
- Add Docker Compose configuration validation.
- Build backend and frontend images in CI.
- Add a database-backed readiness integration test.
- Add an eventual Playwright smoke workflow.

### P2: Dependency and release reproducibility

The frontend has no committed lockfile and CI uses `npm install`. Python dependencies are bounded by version ranges but not locked.

Correction:
- Generate and commit the frontend package lock.
- Use `npm ci` in CI and container builds.
- Add a Python lock/constraints strategy when the dependency set stabilises.
- Pin container images more tightly for deployment builds.

### P2: Akamai integration is currently a safe placeholder

The Terraform file declares the Linode provider but provisions no infrastructure. This is correct under a zero-spend rule, but it must not be described as an Akamai deployment.

Correction:
- Validate provider configuration and Terraform formatting in CI without applying.
- Keep paid resources out of default plans.
- Add deployment modules only after account credits or funding are verified.

## Review conclusion

The foundation is a useful scaffold and its configured CI has passed. It is not yet a working business application, and there is no basis to claim production readiness.

Do not add speculative feature screens or ML models next. First align the product scope and domain model, then implement the first complete vertical slice: identity, project access, projects and tasks.

## Repository handling

The repository was observed as public during this review. Keep it free of DaurComm data and credentials; change visibility to private before any company information, OAuth credentials or historical campaign files are added.

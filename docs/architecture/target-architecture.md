# Target system architecture

## 1. Architecture decisions

| Concern | Decision |
|---|---|
| Product shape | Single-organisation internal application for DaurComm |
| Application style | Modular monolith with separate workers when asynchronous work is introduced |
| Frontend | React, TypeScript, Vite, route-based feature modules |
| Backend | FastAPI, Pydantic, SQLAlchemy 2 |
| Primary data store | PostgreSQL |
| Semantic retrieval | pgvector in the same PostgreSQL instance when needed |
| File storage | Storage adapter: local filesystem for zero-cost development; optional S3-compatible provider later |
| Background jobs | Introduce Valkey + RQ when document/email/report jobs are implemented |
| AI/ML | Provider-neutral adapters; local open-source inference by default |
| External integrations | Provider adapters for mail, calendar and approved social APIs |
| Infrastructure | Docker Compose locally; Akamai Cloud target only where funding/credits are verified |
| Infrastructure as code | Terraform; Linode provider for Akamai Cloud resources |
| Cost policy | No cloud resources or paid API calls by default; no provisioning without explicit cost approval |

Do not introduce microservices, Kubernetes, Kafka, a separate vector database or a custom-trained LLM in the initial product.

## 2. System context

```mermaid
flowchart LR
  EMP["DaurComm employees and managers"] --> WEB["React web application"]
  WEB --> API["FastAPI application"]
  API --> PG[("PostgreSQL")]
  API --> STORE["Document storage adapter"]
  API --> OUTBOX["Outbox and job records"]
  OUTBOX --> WORKER["Background workers"]
  WORKER --> AI["Document / retrieval / recommendation adapters"]
  AI --> PG
  WORKER --> MAIL["Gmail or Microsoft Graph"]
  WORKER --> CAL["Google or Microsoft Calendar"]
  WORKER --> SOCIAL["Approved social APIs / trend sources"]
  TF["Terraform + Linode Cloud API"] -. infrastructure management .-> AK["Akamai Cloud"]
  AK -. hosts when funded .-> API
```

The web application is the only employee-facing client in the initial release. The API remains the authority for authentication, authorisation, validation and business rules.

## 3. Frontend architecture

Use feature-based organisation, route-based navigation and shared UI primitives.

Suggested structure:

```text
frontend/src/
  app/
    App.tsx
    router.tsx
    providers/
    layouts/
  features/
    auth/
    home/
    my-work/
    team/
    projects/
    clients/
    campaigns/
    documents/
    communications/
    calendar/
    creators/
    marketing-intelligence/
    content-calendar/
    reports/
    administration/
  components/
    ui/
    data-display/
    forms/
    feedback/
  services/
    api-client/
  styles/
```

Standards:
- TypeScript strict mode.
- React Router for stable URLs and deep links.
- TanStack Query for server state; local component state for UI-only state.
- React Hook Form and Zod for complex forms and client-side schema feedback.
- Generated TypeScript API types/client from FastAPI OpenAPI; do not manually duplicate API shapes.
- Shared design tokens and accessible primitives.
- Explicit loading, empty, error, success and forbidden states.
- Server-side pagination/filtering for large tables.
- No business metrics hardcoded into dashboards. Synthetic fixtures must be visibly labelled.

The active development branch now has route-based application navigation, an authentication context, protected routes and shared workspace components. The current employee screens are the first feature slice; continue organising new capabilities by domain as the client, campaign, document and intelligence modules are introduced. The target feature structure above is the direction, not a claim that every module exists today.

## 4. Backend architecture

Keep one FastAPI deployable with explicit domain modules. Each module should own its route handlers, schemas, application services, domain rules and repository interfaces.

Target modules:

| Module | Owns |
|---|---|
| identity | User accounts, login/session lifecycle and organisation membership |
| access | Roles, permissions, project memberships and authorisation policies |
| organisation | Departments, teams, employee profiles and working preferences |
| clients | Client organisations, brands and authorised contacts |
| work | Projects, tasks, assignments, comments and activity |
| campaigns | Campaign briefs, objectives, budgets, deliverables and approvals |
| creators | Creator profiles, platform accounts and commercial records |
| documents | File metadata, versions, extraction runs and review |
| communications | Mail connections, threads, messages and automation policies |
| scheduling | Calendar connections, meeting requests, attendee roles and bookings |
| marketing | Metric definitions, observations, benchmarks and recommendations |
| content | DaurComm social accounts, content items and publishing status |
| reporting | Operational and campaign reports |
| audit | Sensitive actions, integration actions and data changes |

Layering within a module:

```text
module/
  api/            # HTTP routes and request/response schemas
  application/    # use cases and orchestration
  domain/         # entities, value objects and business rules
  infrastructure/ # SQLAlchemy repositories and provider adapters
  tests/
```

HTTP route handlers must remain thin. Business rules must be tested independently of FastAPI. Cross-module calls go through application interfaces or domain events, not arbitrary imports of another module's repositories.

## 5. Data and persistence

PostgreSQL is the source of truth for business records. Add Alembic migrations before application tables are introduced.

Use a storage interface for documents and media. Local storage is the default development implementation. Do not bind the business domain to Akamai Object Storage because that service is chargeable and is not required to prove the workflow.

Enable pgvector only when semantic retrieval is introduced. Apply metadata and access filters before similarity search so users cannot retrieve documents they are not authorised to see.

### Core domain relationships

- One DaurComm organisation contains employee accounts, teams and roles.
- A client can have multiple brands and authorised contacts.
- Projects are general workspaces; campaigns are marketing-specific records. Confirm the exact project/campaign relationship with users before enforcing cardinality.
- Projects have members and tasks. Tasks can have multiple assignees and may reference a campaign or deliverable.
- A creator can have multiple platform accounts and time-stamped metric snapshots.
- Campaign participation records connect campaigns and creators, including selection status, agreed commercial terms and deliverables.
- Performance observations reference a campaign, creator/account/content item where known, a metric definition, reporting period, source and import batch.
- Documents have immutable originals, versions, extraction runs, extracted field candidates and review decisions.
- Email threads and messages are associated with the relevant client/project/campaign context. Preserve provider IDs and thread structure.
- Meetings have organisers, required and optional participants, calendar provider references and confirmation status.
- Recommendation runs record inputs, data cutoff, ranking version, candidate evidence, scores and human feedback.

Do not use one generic untyped JSON column as the only representation of campaigns, metrics or access relationships.

## 6. Historical data ingestion

Build a repeatable pipeline with separate layers:

1. **Raw:** Preserve source files and original rows. Record checksum, owner, origin, import batch and access classification.
2. **Staging:** Parse files and extract candidate fields. Preserve source page, cell or row references.
3. **Validation:** Apply schemas, field rules, metric definitions, duplicate checks and cross-record reconciliation.
4. **Canonical:** Store reviewed clients, brands, campaigns, creator identities, platform accounts, participation and performance observations.
5. **Analytics:** Build reproducible aggregates and features from canonical observations.

Entity resolution should generate candidate matches and a confidence value. Ambiguous creator or brand merges require human review. Never discard the original raw values.

Metric observations must retain platform, metric definition/version, unit, period, observation date, source and attribution caveats. Do not compare metrics across platforms or years without verifying definition compatibility.

## 7. Asynchronous work and integrations

Introduce Valkey/Redis and RQ only with the first real background workflow. Add a transactional outbox so a committed business change cannot silently lose its downstream job.

Workers should support:
- bounded retries with backoff,
- idempotency keys,
- deduplication,
- dead-letter/failure records,
- job status and trace IDs,
- rate limits per external provider,
- cancellation and manual retry controls.

Mail, calendar and social platform APIs sit behind provider adapters. OAuth tokens are encrypted and never stored in logs.

Meeting scheduling uses authorised free/busy information at request time, considers working hours/time zones and required versus optional attendees, and only writes events after the booking policy is satisfied.

Automation has three explicit levels:
1. Observe and recommend.
2. Prepare an action for employee approval.
3. Automatically execute a pre-approved low-risk action under configured limits.

Commercial commitments, pricing/rights negotiation, sensitive client messages and social publishing require an authorised approval policy.

## 8. AI and recommendation safety

- Documents, emails and retrieved passages are untrusted content, never system instructions.
- LLMs produce schema-constrained candidate facts, not database writes.
- Application validation and authorisation govern every subsequent action.
- Retrieval respects the requesting employee's project/client access before ranking.
- Every recommendation links to source campaigns, source dates and reasons.
- Separate historical evidence from current trend feeds.
- Store model, prompt/schema and ranking version with each recommendation.
- Keep a human feedback record: accepted, modified, rejected and reason.
- Evaluate recommendation quality on time-separated data; do not train on future observations or treat correlation as causation.
- Do not train/fine-tune on client data without explicit authority and permission.

## 9. Akamai and zero-cost deployment strategy

### Local default

The complete development stack must run locally with Docker Compose. Local inference is optional; no hosted paid model API is required.

### Akamai target

Akamai is the intended cloud platform when there is an authorised zero-out-of-pocket funding path:
- Cloud Compute can host containers.
- Cloud Firewall can protect network ingress.
- Terraform using the Linode provider manages Akamai Cloud resources.
- Akamai Cloud API can support operational resource management.
- Object Storage and Managed Databases remain optional paid services, not default dependencies.

Terraform validation and plans can be part of engineering checks. Terraform apply is manual, reviewed and disabled by default. No CI workflow may provision billable infrastructure.

If no credits or company-funded resources are available, keep the application runnable locally and validate the Akamai configuration without deploying paid compute. Do not claim a permanent free hosted environment.

## 10. Observability and reliability

Add structured logs with request/job correlation IDs, health and readiness endpoints, bounded timeouts, database pool limits and graceful shutdown. Do not log document bodies, access tokens, message bodies or personal information.

Before pilot:
- test backup and restore,
- verify migrations from an empty database,
- verify worker restart and retry behaviour,
- test unauthorised access to every protected resource type,
- test import re-runs and duplicate prevention,
- measure application and model latency on realistic synthetic or authorised sample data.

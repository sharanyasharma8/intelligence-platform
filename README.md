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
- [Marketing intelligence product scope](docs/product/marketing-intelligence.md)
- [Marketing intelligence data contract](docs/architecture/marketing-intelligence-data-contract.md)
- [Marketing intelligence implementation plan](docs/development/marketing-intelligence-implementation-plan.md)
- [Platform architecture and business impact blueprint](docs/platform-blueprint.md)
- [Target system architecture](docs/architecture/target-architecture.md)
- [Domain model direction](docs/architecture/domain-model.md)
- [Foundation review](docs/architecture/foundation-review.md)
- [Delivery roadmap and milestone exit criteria](docs/development/roadmap.md)
- [Security and data handling](docs/security/data-handling.md)
- [AI controls, trust boundaries and evaluation](docs/security/ai-controls.md)
- [CampaignBrief Adaptation Lab](research/campaignbrief-adaptation-lab/README.md)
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

The platform is designed to recover time currently spent moving information between briefs, email, spreadsheets, creator lists, calendars, task trackers and campaign reports. The benefit is not simply fewer clicks. It is a connected operating workflow: verified briefs become campaign workspaces, work is assigned and tracked, historical evidence is reusable, and results flow into reporting.

**Illustrative target: recover 5.75 hours of repetitive work per campaign, or approximately 41% of the six activities modelled below.** This is a planning scenario for the complete target platform, not a measured result of the current employee-workspace release.

### Where the time is expected to be recovered

| Campaign activity | Manual baseline | Assisted target | Time recovered |
|---|---:|---:|---:|
| Brief review and field capture | 1.50 h | 0.75 h | 0.75 h |
| Missing-information follow-ups | 1.00 h | 0.50 h | 0.50 h |
| Creator research and shortlist preparation | 5.00 h | 3.50 h | 1.50 h |
| Internal coordination and meeting scheduling | 1.50 h | 0.75 h | 0.75 h |
| Deliverable and status consolidation | 2.00 h | 1.25 h | 0.75 h |
| Performance data consolidation and report preparation | 3.00 h | 1.50 h | 1.50 h |
| **Total per campaign** | **14.00 h** | **8.25 h** | **5.75 h** |

The model covers selected repetitive administrative and research activities. It does not assume automation of creative production, negotiation, strategic decisions, client waiting time or final approvals.

### Capacity and indicative cost value

At an assumed 160 productive hours per employee work-month and an illustrative loaded employee cost of ₹500–₹800 per productive hour:

| Campaigns per month | Capacity recovered | Work-month equivalent | Indicative monthly capacity value |
|---:|---:|---:|---:|
| 10 | 57.5 h | 0.36 | ₹28,750–₹46,000 |
| 20 | 115 h | 0.72 | ₹57,500–₹92,000 |
| 30 | 172.5 h | 1.08 | ₹86,250–₹1,38,000 |

At 20 campaigns per month, the model translates to **1,380 hours of annual capacity** and **₹6.9–₹11.04 lakh of annual capacity value**.

These figures represent gross value of released employee capacity, not net savings, profit, revenue or guaranteed ROI. They exclude platform build and maintenance, onboarding, hosting, storage, backups, inference hardware, integration charges and support. Released time becomes a direct cash saving only when it avoids an actual expense; otherwise, it creates capacity for additional delivery, stronger client service and higher-value work.

### Who is expected to use it

| Internal team | Expected use and benefit |
|---|---|
| Account and client servicing | Keep client context, campaign requirements, clarifications and approvals together; reduce repeated status chasing |
| Campaign and project managers | Coordinate owners, tasks, due dates, deliverables and blockers in one campaign workspace |
| Influencer and creator operations | Reuse creator profiles and historical observations; prepare shortlists with traceable evidence |
| Strategy and research | Find comparable campaigns and supporting data faster; review explainable recommendations |
| Creative and content teams | Work from verified briefs, brand guidelines, asset versions and approval status |
| Analytics and reporting | Reduce manual data consolidation and metric reconciliation; produce more consistent reports |
| Leadership and operations | Review authorised workload, campaign progress, risks and delivery capacity |

The platform is intended to support professional judgement, not replace it or measure employees through activity surveillance.

### Client engagements expected to benefit

The first release is an internal DaurComm workspace. Employees use it to operate client work; an external client portal is not part of the initial pilot.

- **Influencer and creator campaigns:** brief verification, creator discovery, shortlists, outreach context, deliverables and performance.
- **UGC and content production:** production assignments, asset versions, review cycles, usage information and delivery status.
- **PR and brand awareness:** objectives, milestones, activity records, approvals, coverage evidence and outcome summaries.
- **Always-on social media retainers:** content calendars, drafts, assets, approvals, publishing status and recurring reports.
- **Lead generation and research:** target definitions, research activity, source references, progress and measurable outcomes.
- **Website, application and integrated digital projects:** project plans, milestones, ownership, approvals, risks and delivery reporting.

### Proposed adoption path

| Stage | Planning cohort | Purpose |
|---|---:|---|
| Controlled internal pilot | 8–12 employees | Include account servicing, campaign operations, creator operations, content, research/reporting and managers |
| Client-workflow pilot | 3–5 client workspaces | Test different service lines, rather than validating only one campaign type |
| Wider internal rollout | 20–40 employees | Expand after role access, support processes and end-to-end workflows are proven |
| Broader client coverage | 10–20 active client workspaces | Illustrative capacity envelope, subject to observed workload and performance |

Employee numbers, client counts, campaign volumes, activity durations and hourly costs are planning assumptions. They are not verified DaurComm headcount, customer counts, current operating costs or achieved savings. A pilot must measure baseline effort and compare like-for-like campaigns before reporting realised impact.

**Full methodology:** [Platform architecture and business impact blueprint](docs/platform-blueprint.md), including assumptions, calculation details, pilot measurement definitions, target architecture and rollout milestones.

## Current implementation

The `foundation/application-shell` branch contains the responsive application shell, FastAPI health endpoints, local PostgreSQL, Docker Compose, CI and the initial product/architecture documentation.

The `feature/identity-project-workspace` branch builds the operational foundation and the first client-to-campaign workflow:
- Organisation and employee identity, Argon2 password hashing, short-lived JWT authentication and first-administrator bootstrap.
- Organisation-scoped sign-in, first-login password-change enforcement and administrator-managed employee account lifecycle.
- Project workspaces, membership, tasks, multiple assignees and backend-enforced project/task permissions.
- Project activity history for project changes, membership, tasks, assignments and campaign lifecycle events.
- Client accounts and client-owned brands, with duplicate-name checks scoped to the organisation or client.
- Client contact directory with tenant-safe client links, manager/admin write controls, project-scoped employee reads, contact methods, preferred channel/language, soft deactivation and one active primary contact per client.
- Communication preferences are stored as operational context only; they are not messaging consent or permission to send.
- Campaign records with engagement type, objective, lifecycle status and date range.
- Required campaign-to-client and campaign-to-project links, with an optional brand that must belong to the selected client.
- Database constraints that keep campaign, client, brand and project relationships within the same organisation.
- Non-admin campaign reads require membership in the linked project. Employee client/brand reads are limited to accounts linked to campaigns in accessible projects; managers and administrators can view and manage client/brand accounts organisation-wide.
- Campaign deliverables with owner, format, quantity, due date and project-scoped access.
- Controlled deliverable lifecycle: planned, in progress, submitted, changes requested and approved.
- Assigned employees can start and submit their own deliverables. Project owners/editors can review submitted work, request changes with a required explanation or approve it.
- Immutable-by-API review history stores reviewer, decision, comment and timestamp. Self-approval is blocked, and submitted/approved deliverables cannot be edited.
- Deliverable creation, updates, submissions and review decisions appear in the linked project activity timeline.
- Frontend client/brand management, campaign listing, campaign detail, deliverable assignment, submission, review actions and approval history.
- Campaign budgets use fixed-precision decimal amounts with an explicit three-letter currency.
- An append-only campaign ledger records charges and credits with category, incurred date, optional invoice/source reference and creator.
- The API calculates charges, credits, net spend and remaining budget from ledger entries. Campaign currency is locked after the first cost entry; no foreign-exchange conversion is applied.
- Campaign detail includes a budget editor, cost/credit entry form and cost ledger.
- Organisation-scoped campaign metric definitions use versioned codes, platforms, units and formula notes. Definition changes create a new version rather than editing historical meaning.
- Append-only campaign metric observations retain value, definition version, reporting period, source name/reference, optional source snapshot date, attribution notes and recorder.
- Campaign performance observations are displayed individually. Values across different units or definition versions are not aggregated or presented as reconciled results.

These features are under active development in open draft PRs and are not merged into `main`. The latest fully tested code head `5180a9d3899f187a8488fad4d729b60482ff9064` passed backend Ruff and all 24 API tests, frontend typecheck/build, and Docker Compose migration/startup/readiness checks on 29 December 2026 ([Actions run](https://github.com/sharanyasharma8/intelligence-platform/actions/runs/52517621072)). Versioned metric definitions and source-linked observations are implemented; reconciled performance reporting remains outstanding.

Not implemented yet: reconciled campaign performance reporting, brief upload and extraction, historical data ingestion, creator records and recommendations, email/calendar integrations, durable background workflows, and the broader organisation-wide audit trail. The metric observation ledger is not yet a source-reconciliation or reporting engine.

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

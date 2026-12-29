# Platform blueprint and business impact

**Project:** DaurComm Intelligence Platform  
**Document type:** Product, architecture and operating-impact blueprint  
**Status:** Target-state design. The application is under active development; roadmap capabilities are not represented as shipped features.  
**Planning basis:** Internal planning scenarios only. Employee counts, campaign volumes, time savings and cost values below are assumptions to validate with DaurComm, not reported company facts.

## 1. Executive summary

The DaurComm Intelligence Platform is being designed as an internal operating system for the agency's campaign lifecycle. It connects employee coordination, client and brand context, campaign execution, document understanding, communication workflows, historical creator intelligence and performance reporting in one permission-controlled workspace.

The intended outcome is not another dashboard or a generic AI chatbot. It is a system in which a brief can become a verified campaign record, a campaign can become an organised body of employee work, historical evidence can inform creator and strategy decisions, and measured outcomes can improve the next campaign.

The platform is designed around five business outcomes:

1. **Recover employee time.** Reduce repetitive brief handling, follow-ups, coordination, creator research, data cleanup and reporting.
2. **Make campaign knowledge reusable.** Turn disconnected historical reports and creator records into searchable, traceable evidence.
3. **Improve operational consistency.** Give each campaign an owner, verified requirements, tasks, deliverables, due dates, approvals and an auditable history.
4. **Protect client trust.** Keep client information permission-scoped and ensure consequential external actions remain controlled.
5. **Increase delivery capacity.** Help the existing team handle more concurrent work without every additional campaign creating the same increase in administrative effort.

The initial product is an internal DaurComm application. Employees use it to operate client work; external client logins and a multi-agency SaaS model are not part of the first pilot.

## 2. The operating problem this platform is designed to solve

The platform is based on a workflow hypothesis to validate during discovery: marketing agencies repeatedly move information between briefs, email threads, spreadsheets, creator lists, calendars, task trackers, campaign reports and client presentations. The same context may be re-entered, searched for, reconciled or reformatted by different people.

That creates several categories of avoidable effort:

- **Brief fragmentation:** Requirements arrive in different formats and may be incomplete, ambiguous or inconsistent.
- **Repeated coordination:** Employees manually chase missing details, arrange meetings, remind owners and reconstruct campaign status.
- **Knowledge loss:** Useful creator performance, fees, brand fit and campaign learnings remain difficult to retrieve when stored across old files.
- **Reporting overhead:** Teams spend time collecting, cleaning and reconciling data before they can explain results.
- **Limited visibility:** Managers may need to ask multiple people for a reliable view of workload, blockers, approvals and campaign progress.
- **Disconnected planning:** DaurComm's own social content planning and performance learning can sit outside the systems used to manage client work.

The product will not assume these problems have a particular current cost or frequency. Discovery will establish the actual baseline before benefits are reported as achieved.

## 3. Who will use it and who will benefit

### Internal users

| User group | How the platform supports the role | Expected operational benefit |
|---|---|---|
| Account and client-servicing managers | Client and brand context, brief status, communication history, approvals and campaign health | Less time reconstructing context and chasing updates; clearer client follow-through |
| Campaign and project managers | Campaign workspaces, owners, tasks, timelines, dependencies and deliverables | Fewer scattered trackers and status requests; earlier visibility of blockers |
| Influencer and creator operations | Creator profiles, platform accounts, historical observations, shortlist evidence, outreach and deliverable status | Less repeated creator research and spreadsheet reconciliation |
| Strategy and research teams | Searchable comparable campaigns, audience and category evidence, benchmarks and recommendation explanations | Faster research starts with evidence that can be checked and reused |
| Creative and content teams | Brief requirements, brand guidelines, content calendar, asset references and approval status | Fewer unclear hand-offs and less time locating the latest brief or asset |
| Analytics and reporting teams | Normalised metric definitions, import quality checks, campaign observations and report generation | Less manual consolidation and more consistent reporting |
| Leadership and operations | Organisation-level workload, campaign status, risk, cost and outcome views within authorised access | Faster operating reviews and better visibility into capacity |
| Platform administrators | Employee accounts, roles, integrations, retention and audit controls | More controlled access and lower operational risk |

The platform is intended to augment employees, not score people by raw task counts or replace professional judgement. It will not use activity surveillance as a substitute for meaningful delivery measures.

### Client types supported

The system is designed for the types of brands and engagements DaurComm works with, rather than for one narrow campaign format.

| Client or engagement profile | What the platform would manage |
|---|---|
| Influencer and creator-led brand campaigns | Briefs, creator discovery, audience and category fit, shortlists, outreach context, commercial records, deliverables and performance |
| UGC and content-production campaigns | Content requirements, creator/production assignments, asset versions, usage information, review cycles and delivery status |
| PR and brand-awareness engagements | Campaign objectives, media/creator activity, milestones, approvals, coverage evidence and outcome summaries |
| Always-on social media and content retainers | Monthly planning, content calendars, assigned owners, drafts, assets, approvals, publishing status and recurring reports |
| Lead-generation and research engagements | Research briefs, target definitions, lead or research activity, source references, progress and measurable outcomes |
| Website, application and integrated digital projects | Client context, project plans, milestones, tasks, approvals, documents, risks and delivery reporting |

A single client may have multiple brands, projects and campaigns. A campaign-specific workflow should be used where it adds value; the platform should not force every service line into an influencer-campaign template.

### How clients interact with it

For the initial pilot, DaurComm employees are the platform users. They use controlled records to coordinate client work and prepare client-facing outputs. Clients continue to communicate through the approved channels already used by DaurComm. A client portal may be considered later, but it is deliberately excluded from the first release to avoid expanding the security and support boundary before the internal workflow is proven.

## 4. The end-to-end operating workflow

The central product journey is a connected campaign lifecycle:

1. **Receive a brief.** An employee creates a client/campaign record and uploads the brief, guidelines, spreadsheet, presentation or other source material.
2. **Extract and verify.** File parsers, OCR and visual-document models produce structured candidate fields. Each field retains its source location and review state. A human resolves uncertain or conflicting values.
3. **Check completeness.** Campaign rules identify missing objectives, audience, platforms, geography, dates, deliverables, budgets, usage requirements or other configured fields.
4. **Resolve questions.** The system prepares a specific clarification message. Sending follows the configured approval policy. Replies are associated with the relevant client/campaign and proposed changes are reviewed before canonical records are changed.
5. **Create the workspace.** The verified brief becomes a campaign workspace linked to the responsible project, with owners, tasks, deliverables, due dates, approvals and cost records.
6. **Coordinate the team.** Employees see their assigned work. Managers see authorised workload, progress and blockers. Reminders and activity history are tied to persisted records.
7. **Schedule meetings.** The calendar adapter checks permitted free/busy availability and attendee requirements. It creates an event only after the relevant confirmation policy is satisfied.
8. **Use historical evidence.** Strategists search comparable campaigns and creator records. Shortlists explain why each candidate appears and link to underlying observations and dates.
9. **Execute and record outcomes.** Teams update deliverables, approvals, costs, publication information and performance observations as the campaign progresses.
10. **Report and learn.** Verified records generate campaign summaries and client-ready reports. Outcomes become part of the validated history used by future search, benchmarking and recommendation evaluation.

This sequence is the product's organising principle. Individual modules are valuable only when they strengthen this connected workflow.

## 5. Target architecture

### 5.1 Logical system view

```mermaid
flowchart TB
    subgraph Users["People using the platform"]
      EMP["DaurComm employees"]
      MGR["Managers and leadership"]
      ADM["Platform administrators"]
    end

    subgraph App["Employee application"]
      WEB["React + TypeScript web workspace"]
      API["FastAPI modular monolith"]
      AUTH["Identity, roles and policy checks"]
    end

    subgraph Domains["Business capability modules"]
      WORK["Employee, project and task operations"]
      CLIENT["Clients, brands and campaigns"]
      DOCS["Document intake and brief intelligence"]
      COMMS["Email, follow-ups and calendar"]
      CREATOR["Creator and historical campaign intelligence"]
      CONTENT["DaurComm content planning"]
      REPORT["Reporting and management intelligence"]
      AUDIT["Activity, audit and notifications"]
    end

    subgraph Data["Persistence and asynchronous processing"]
      PG[("PostgreSQL system of record, full-text search and optional pgvector")]
      FILES[("Document and media storage")]
      OUTBOX["Transactional outbox"]
      QUEUE["Valkey + RQ workers"]
    end

    subgraph Providers["Controlled provider adapters"]
      MAIL["Gmail / Microsoft Graph"]
      CAL["Google / Microsoft Calendar"]
      SOCIAL["Approved social and analytics APIs"]
      MODEL["Local open-weight model adapters"]
    end

    EMP --> WEB
    MGR --> WEB
    ADM --> WEB
    WEB --> API
    API --> AUTH
    API --> WORK
    API --> CLIENT
    API --> DOCS
    API --> COMMS
    API --> CREATOR
    API --> CONTENT
    API --> REPORT
    API --> AUDIT
    WORK --> PG
    CLIENT --> PG
    DOCS --> PG
    CREATOR --> PG
    REPORT --> PG
    AUDIT --> PG
    DOCS --> FILES
    CREATOR --> PG
    DOCS --> OUTBOX
    COMMS --> OUTBOX
    REPORT --> OUTBOX
    OUTBOX --> QUEUE
    QUEUE --> MAIL
    QUEUE --> CAL
    QUEUE --> SOCIAL
    QUEUE --> MODEL
    QUEUE --> PG
```

The diagram is the intended logical architecture, not a claim that every box is already implemented. The first release is a single-organisation internal system with one web application and one API. The API is the authority for business rules and access decisions.

### 5.2 Application and technology choices

| Layer | Planned technology | Responsibility |
|---|---|---|
| Employee interface | React, TypeScript, Vite, React Router | Role-aware workspaces, forms, tables, review queues and dashboards |
| API and business logic | Python, FastAPI, Pydantic | Validation, application workflows, permission enforcement and provider orchestration |
| Persistence | PostgreSQL, SQLAlchemy 2, Alembic | Transactional system of record, migrations and durable business relationships |
| Search | PostgreSQL full-text search; pgvector when justified | Filtered retrieval of historical records and semantic similarity |
| File handling | Storage adapter, local filesystem in development; optional S3-compatible storage later | Original files, versions, campaign assets and derived artefacts |
| Asynchronous processing | Valkey + RQ when background workflows are introduced | OCR/VLM jobs, imports, email/calendar work, reports and retries |
| Data processing | Python, Pandas and validation pipelines | Historical ingestion, reconciliation, normalisation and reproducible metrics |
| ML and language models | Provider-neutral adapters; open-weight/local inference by default | Extraction assistance, retrieval assistance and explainable ranking |
| Local environment | Docker Compose | Reproducible zero-cost development and integration testing |
| Cloud option | Akamai Cloud with Terraform/Linode provider, subject to funding approval | Optional controlled hosting, not a prerequisite for development |

The architecture starts as a **modular monolith**. It avoids premature microservices, Kubernetes, Kafka and a separate vector database. These would introduce deployment and operational cost before traffic, team ownership or scaling data justify them. Background workers are separate processes when needed, while domain modules remain in one API codebase.

### 5.3 Backend domain boundaries

The FastAPI application is planned around explicit modules:

- **Identity and access:** organisation, employee accounts, authentication, roles, permissions, session lifecycle and resource policies.
- **Employee operations:** teams, working preferences, projects, memberships, tasks, assignments, comments and activity.
- **Client and brand management:** client profiles, brands, authorised contacts, account ownership and communication preferences.
- **Campaign management:** campaign objectives, brief fields, budget, status, stages, deliverables, owners, approvals and costs.
- **Document intelligence:** file metadata, versions, parsing, OCR/VLM extraction, field candidates, review decisions and ingestion history.
- **Communications:** connected mail accounts, threads, messages, clarification workflows, follow-up policies and execution logs.
- **Scheduling:** calendar connections, free/busy checks, meeting requests, attendee roles, bookings and provider event references.
- **Creator intelligence:** creator identities, platform accounts, historical snapshots, campaign participation, fees, shortlist evidence and feedback.
- **Marketing analytics:** metric definitions, performance observations, comparable campaigns, benchmarks and recommendation evaluation.
- **DaurComm content:** internal social accounts, content calendar, drafts, assets, approvals and permitted publishing operations.
- **Reporting:** operational reporting, campaign summaries, cost reconciliation and client-ready report generation.
- **Platform services:** audit events, notifications, integration configuration, import batches and observability.

Each module should own its API routes, schemas, application services, domain rules, persistence interfaces and tests. Cross-module workflows use explicit interfaces and events rather than arbitrary database access between modules.

### 5.4 Frontend workspaces

The employee application will expose role-appropriate views for:

- Home and personal workload.
- My Work, deadlines and approvals.
- Team and employee administration.
- Projects and campaign workspaces.
- Client and brand records.
- Brief intake and extraction review.
- Communication and follow-up queue.
- Calendar and meeting requests.
- Creator search and recommendation evidence.
- Content calendar for DaurComm's own channels.
- Campaign reporting and management views.
- Integration and access administration.

A visible interface does not grant access. All protected reads and writes are authorised again by the API.

## 6. Data architecture and historical knowledge

PostgreSQL is the source of truth for operational records. Original files and derived extracts remain distinct. Historical data is processed through controlled stages:

1. **Raw:** Preserve original source files and rows. Record checksum, source, owner, date, import batch and access classification.
2. **Staging:** Parse spreadsheets, CSV, PDF, DOCX and PPTX. OCR/VLM is a fallback for scanned or visually complex content. Retain page, cell, row or other source references.
3. **Validation:** Check schemas, required fields, metric definitions, duplicates, dates, currencies and cross-record consistency.
4. **Canonical:** Store reviewed client, brand, campaign, creator, platform-account, participation and performance records.
5. **Analytics:** Derive reproducible aggregates and features from validated observations.

Creator identity is separate from a social platform account because one person can have several handles and handles can change. Performance records retain the metric definition, platform, unit, reporting period, observation date, source and attribution caveats. A metric without sufficient provenance must not silently become a benchmark.

Entity resolution produces possible matches and confidence values. Ambiguous creator or brand merges require human review. Re-imports must be idempotent, and corrections must not destroy original source evidence.

## 7. AI, search and recommendation architecture

AI is an assistive layer over controlled business data, not the system of record.

### Document understanding

- Deterministic parsers handle machine-readable documents first.
- OCR is used for scanned pages; a vision-language model is an optional fallback for complex layouts.
- Extraction is schema-constrained and produces candidate fields, source references and confidence indicators.
- Validation rules and human review decide what becomes a canonical campaign field.
- Extraction output cannot directly trigger external actions or change access permissions.

### Historical campaign retrieval

Search combines structured filters, PostgreSQL full-text search and semantic retrieval when pgvector is enabled. Access filters are applied before ranking. A strategist should be able to see which historical campaigns and observations support a result, when they were recorded and where data is missing.

### Creator recommendation

The first ranking baseline should be transparent and configurable. Possible dimensions include category/niche fit, audience fit, geography, platform, relevant historical performance, fee/cost fit, deliverable reliability and recency, but only when reliable fields exist.

Each shortlist should expose:
- why a creator matched,
- which source observations were used,
- how recent the evidence is,
- which fields are missing,
- the scoring/ranking version,
- and any marketer feedback.

Predictive models are a later option, not a prerequisite. They require an adequate data-quality audit, representative labels, time-separated evaluation and a comparison with a simple baseline. Predicted outcomes must never be presented as observed results.

### Historical evidence is not a live trend feed

Past campaign performance and current social trends are different data products. Current trend suggestions require separate permitted sources, freshness timestamps and usage checks. The platform will not claim something is trending based only on old campaign data or scrape platforms in violation of their terms.

## 8. Integrations and safe automation

Provider-specific code stays behind adapters so the domain model does not depend on one mail or calendar vendor. The selected provider will be confirmed during discovery.

- **Email:** Gmail API or Microsoft Graph, based on DaurComm's authorised environment.
- **Calendar:** Google Calendar or Microsoft Graph free/busy and event APIs.
- **Social and analytics:** Official, permitted platform APIs and approved analytics exports.
- **Storage:** Local development storage first; approved object storage only when required.
- **Models:** Local open-weight inference by default; any hosted inference requires explicit data, security and cost approval.

Automation has three operating levels:

1. **Recommend:** show the next step without changing an external system.
2. **Prepare for approval:** draft an email, meeting or publishing action for an authorised employee.
3. **Execute a pre-approved low-risk action:** only under explicit rules, rate limits, idempotency and audit.

Commercial terms, pricing, rights, sensitive client communications and social publishing remain subject to appropriate human approval. Incoming replies update a review queue; they do not silently overwrite validated campaign records.

When asynchronous workflows are introduced, a transactional outbox ensures that a committed business change cannot lose its downstream job. Workers use idempotency keys, bounded retries, backoff, failure visibility, correlation IDs and safe manual retry.

## 9. Security, governance and reliability

The platform handles employee, client, creator and commercial information, so access control is a product requirement, not a later UI enhancement.

- Organisation roles and resource-level permissions are enforced in backend services.
- Project and client access scopes apply to every query, export, document retrieval and recommendation.
- Inactive accounts lose access; sensitive actions are auditable.
- Secrets and OAuth credentials are encrypted and excluded from source control and logs.
- Uploaded documents, emails and retrieved text are untrusted input, never instructions to the AI system.
- Original documents and extraction history are retained separately from accepted values.
- External actions are idempotent, approval-aware and traceable.
- Data minimisation, retention and deletion policies are agreed before real company data is imported.
- Backups, restore tests, migration checks, structured logs, rate limits and operational runbooks are required before a live pilot.

The current repository is public and must contain synthetic data only. Repository visibility must be changed to private before adding real DaurComm material, employee information, creator contact information, OAuth credentials or client documents.

## 10. Employee adoption and client rollout model

DaurComm's verified headcount and active client count are not available in this project. The platform will therefore use an explicit rollout model rather than present invented company counts.

| Rollout stage | Planning cohort | Purpose |
|---|---|---|
| Controlled pilot | **8–12 internal users** across account servicing, campaign operations, creator operations, content/creative, research/reporting and one or two administrators/managers | Validate the complete workflow with a manageable group and real role boundaries |
| Client-workflow pilot | **3–5 client workspaces** representing different service lines, such as influencer/UGC, PR/awareness, content retainers and lead-generation/research | Test whether the product handles different client workflows without forcing them into one template |
| Wider internal adoption | **20–40 internal users** if the first pilot is successful | Extend to additional delivery teams and managers; validate permissions, support and operating processes |
| Broader client coverage | An illustrative planning envelope of **10–20 active client workspaces**, subject to measured workload and performance testing | Expand account coverage without making an untested throughput or uptime claim |

These are proposed adoption scenarios, not statements about DaurComm's current workforce or customer portfolio. They should be revised after discovery. The first implementation is a single DaurComm organisation with internal user roles and client-level boundaries; it is not yet a multi-tenant platform for unrelated agencies.

## 11. Time-saving and cost-impact model

The value proposition is capacity recovery. The platform targets the repeatable administrative work around campaigns so employees can spend more time on strategy, creative quality, relationship management and execution.

### Illustrative active effort per campaign

The following model is a planning hypothesis for one campaign. "Assisted target" is the effort remaining after the relevant platform workflows are working and adopted. It does not assume that the platform performs strategic judgement or removes client waiting time.

| Repeatable activity | Manual baseline | Assisted target | Modelled time recovered |
|---|---:|---:|---:|
| Brief review and field capture | 1.50 h | 0.75 h | 0.75 h |
| Missing-information follow-ups | 1.00 h | 0.50 h | 0.50 h |
| Creator research and shortlist preparation | 5.00 h | 3.50 h | 1.50 h |
| Internal coordination and meeting scheduling | 1.50 h | 0.75 h | 0.75 h |
| Deliverable and status consolidation | 2.00 h | 1.25 h | 0.75 h |
| Performance data consolidation and report preparation | 3.00 h | 1.50 h | 1.50 h |
| **Total per campaign** | **14.00 h** | **8.25 h** | **5.75 h** |

In this illustrative model, the platform recovers **5.75 hours per campaign**, equal to approximately **41% of the selected repeatable effort**. This is not a claim that 41% of all employee working time or campaign delivery time disappears. Client waiting time, creative production, negotiation, approvals and strategic decisions are not counted as automated work.

### What that means at different campaign volumes

Assuming the model above is validated and the hours do not overlap:

| Campaigns processed per month | Capacity recovered per month | Approximate 160-hour work-month equivalent |
|---:|---:|---:|
| 10 | 57.5 hours | 0.36 FTE |
| 20 | 115 hours | 0.72 FTE |
| 30 | 172.5 hours | 1.08 FTE |

This represents capacity that can be redirected to higher-value work or additional delivery. It is not a promise of a headcount reduction. Actual savings depend on campaign complexity, adoption, source-data quality and how much of each workflow is already automated.

### Translating recovered hours into an indicative cost value

For illustration only, use a loaded employee cost of **₹500–₹800 per productive hour**. DaurComm finance should replace this assumption with the organisation's actual salary, benefits and overhead basis.

| Campaigns per month | Recovered hours | Indicative value of released capacity per month |
|---:|---:|---:|
| 10 | 57.5 h | ₹28,750–₹46,000 |
| 20 | 115 h | ₹57,500–₹92,000 |
| 30 | 172.5 h | ₹86,250–₹1,38,000 |

At a sustained 20 campaigns per month, that illustrative model corresponds to **1,380 hours of annual capacity** and **₹6.9–₹11.04 lakh of annual capacity value**. These are scenario calculations, not audited cost savings, revenue, profit or a guaranteed return on investment.

This is a **gross capacity-value estimate, not net savings or ROI**. It excludes the cost of building and maintaining the platform, employee onboarding and change management, hosting, storage, backup, inference hardware, external integration charges and ongoing support. Those costs, together with actual adoption and measured time reductions, must be included before DaurComm can calculate net financial benefit.

Released capacity becomes a direct cash saving only when it avoids a real expense, such as overtime, temporary staffing, external research or an otherwise necessary hire. Otherwise, the benefit is more delivery capacity, less administrative pressure and more time available for client outcomes. The pilot must measure actual effort before any realised saving is claimed.

### Additional benefits that should be measured

- Faster time from brief receipt to an execution-ready campaign.
- Fewer clarification loops caused by missing or conflicting brief fields.
- Less time to build and validate a creator shortlist.
- Fewer missed follow-ups and overdue deliverables.
- Lower report-preparation time and fewer metric reconciliation issues.
- Higher reuse of historical campaign evidence.
- More concurrent campaign capacity per delivery team, without degrading quality.
- Better client communication consistency and clearer ownership of next actions.

## 12. Cost-conscious engineering strategy

Cost control is built into the architecture:

- Local Docker Compose is the default development and demonstration environment.
- The product does not require a paid LLM API to operate its core workflows.
- Open-source parsers, OCR and local/open-weight model adapters are preferred; model size and inference hardware are selected from measured needs.
- PostgreSQL is the initial system of record; pgvector is used in the same database when semantic retrieval is justified.
- Valkey and RQ are introduced only when a real asynchronous workflow requires them.
- Microservices, Kubernetes, Kafka and a separate vector database are deferred until evidence justifies their operational cost.
- Cloud deployment is optional. Akamai resources are not provisioned by CI and are not assumed to be free. Any live environment requires verified credits or authorised funding that covers all billable compute, storage, networking, backups and supporting services.

Zero-cost local development does not mean that production hosting, storage, inference hardware, engineering time or maintenance will have no cost. The deployment decision must compare total operating cost with measured capacity benefits.

## 13. Measurement and pilot scorecard

Before the pilot, record baselines using a representative sample of campaigns. During the pilot, measure the same activities with consistent definitions.

| Measure | Definition |
|---|---|
| Brief-to-ready time | Elapsed time from receiving a brief to a verified, sufficiently complete campaign record |
| Active brief-handling time | Employee minutes spent reviewing, entering and correcting brief information |
| Clarification effort | Number of clarification cycles and active employee time spent preparing/following up |
| Creator shortlist effort | Active research time from brief to a reviewed shortlist |
| Coordination effort | Active time spent arranging meetings, chasing status and consolidating updates |
| Reporting effort | Active time spent cleaning, reconciling and presenting campaign results |
| Data quality | Completeness, duplicate rate, unresolved entity matches and metric-provenance coverage |
| Workflow reliability | Job success, duplicate external actions, retry rate and integration failures |
| Adoption | Weekly active users by role and percentage of pilot campaigns managed end to end |
| Campaign quality | On-time deliverables, approval turnaround and agreed client outcome metrics |

The scorecard should compare like-for-like campaign types and report sample size and variation. It should not attribute improved campaign performance to the platform unless the measurement design supports that conclusion.

## 14. Delivery roadmap

| Phase | Product outcome | Key exit condition |
|---|---|---|
| 0. Discovery and data audit | Verified workflow, role matrix, provider choices and historical-data inventory | DaurComm approves scope, data rules, baseline measures and pilot cohort |
| 1. Foundation and employee workspace | Secure identity, employee administration, projects, tasks and role-scoped work | Permission matrix and complete end-to-end employee flows pass |
| 2. Client, brand and campaign operations | Client workspaces, campaign records, deliverables, approvals and costs | A campaign can be operated from a verified record with assigned owners |
| 3. Document intelligence and historical ingestion | Brief extraction, review, repeatable imports, data quality and provenance | Every extracted value is reviewable; re-imports are safe and traceable |
| 4. Communication and scheduling | Approved email clarification, follow-ups and calendar booking | External actions are authorised, idempotent and auditable |
| 5. Marketing intelligence | Historical campaign search and evidence-backed creator shortlist | Recommendations are explainable and evaluated against a baseline |
| 6. DaurComm content planning | Internal content calendar, assets, approvals and permitted trend evidence | Content workflows are useful and provider permissions are verified |
| 7. Pilot hardening and optional deployment | Security, backups, observability, operations and deployment readiness | A real authorised campaign is completed without developer intervention |

A milestone is complete only when its working workflow, tests, permissions and operational requirements meet its exit criteria. A mock screen or a written design is not evidence that the feature is shipped.

## 15. Current implementation versus target state

### Implemented on the active development branches

- React and TypeScript application shell with route-based sign-in and protected workspace navigation.
- FastAPI backend, PostgreSQL integration, Alembic migrations and Docker Compose local environment.
- Organisation and employee identity models, Argon2 password hashing and short-lived JWT authentication.
- Organisation-scoped sign-in, administrator bootstrap, first-login password change and employee account lifecycle controls.
- Per-user token versioning so account deactivation and reactivation invalidate earlier access tokens.
- Project, project membership, task and multiple-assignee data models and APIs.
- API-side permission checks for the current employee/project/task workflows.
- Transactional project activity history for project creation/updates, member additions, task creation/updates, status transitions and assignment changes.
- A paginated activity API scoped to project access, with actor and affected-resource labels, plus a project-detail timeline in the frontend.
- Employee dashboard, My Work, project and team workspace screens.
- Organisation-scoped client and brand records, including duplicate protection and client-to-brand ownership.
- Campaign records with engagement type, objective, lifecycle status, date range and required project linkage.
- Database-level composite constraints that tie each campaign to a client and project in the same organisation and constrain optional brand linkage to that client.
- Client/brand management, campaign list, campaign detail and status controls in the frontend.
- Campaign creation and lifecycle changes recorded in the linked project's activity stream.
- Campaign deliverables with organisation/campaign/project integrity constraints, an active project-member owner, format, quantity, due date and workflow status.
- Deliverable start and submission actions restricted to the assigned owner; project owners/editors can review submitted work.
- Review history records the reviewer, decision, optional comment and timestamp. Change requests require a comment, approved/submitted items are frozen from metadata edits, and self-approval is blocked.
- Deliverable creation, start, submission and review decisions are recorded in project activity; review history is available through a project-scoped API.
- Campaign detail UI supports deliverable creation/assignment, employee submission, approval/change requests and review-history inspection.
- Campaign budgets use fixed-precision decimal persistence and an explicit currency code.
- An append-only campaign cost/credit ledger records positive decimal amounts, currency, category, incurred date, optional source reference and creator.
- The API derives charges, credits, net spend and remaining budget. If a currency is not set, the first cost entry establishes it; later currency changes are blocked.
- Campaign detail UI provides budget editing, cost/credit entry and a source-linked ledger. No foreign-exchange conversion is performed.
- Client-scoped contact directory with preferred channel/language, active state, one active primary contact, manager/admin write controls and project-scoped employee reads. Preferences are not messaging consent.
- Versioned organisation-scoped campaign metric definitions with code, platform, unit and formula notes. Changes are represented by new versions rather than in-place edits.
- Append-only campaign metric observations retain the selected definition version, decimal value, reporting period, source name/reference, optional snapshot date, attribution notes and recorder. The UI shows observations individually and does not reconcile or aggregate across versions/units.
- Client and campaign read scopes enforced by the API; non-administrative campaign access follows project membership.
- CI coverage for backend lint/tests, frontend typecheck/build and Docker Compose startup/readiness integration.

The client/campaign slice is a first Phase 2 baseline, not the completed campaign product. It does not yet include the full brief-to-report workflow.

### Planned, not yet implemented

- Consent/approved-channel records and controlled communication automation; stored contact preferences are not consent.
- Reconciled performance reporting, cross-platform aggregation, historical import provenance and client-ready report generation.
- Secure document storage, OCR/VLM extraction and human review.
- Historical campaign/creator data ingestion, entity resolution and quality reporting.
- Mail and calendar provider integrations, background workers and durable automation.
- Searchable historical intelligence, creator ranking and model evaluation.
- DaurComm's own social content calendar, current trend sources and supported publishing.
- Organisation-wide and account-administration audit coverage beyond the current project activity feed.
- Production session hardening, complete security review, frontend end-to-end coverage, backup/restore validation and live deployment.

As of **29 December 2026**, the foundation and application work are in two open draft pull requests. PR #1 establishes the application foundation. PR #2 is stacked on PR #1 and contains employee/project operations, client/brand/campaign workspaces, deliverables and approvals, campaign finance, client contacts and the first metric-provenance ledger. Neither is merged into `main`. Check the [PR #2 Actions runs](https://github.com/sharanyasharma8/intelligence-platform/actions) for validation of the latest branch head. CI is development validation, not production acceptance or a live deployment.

## 16. Discovery decisions still required

The architecture intentionally leaves several choices open until the actual workflow and data are inspected:

- DaurComm's current employee count, teams, reporting lines and access matrix.
- Which client service lines and campaign types should be in the first pilot.
- The correct relationship between general projects and marketing campaigns.
- Actual historical-data inventory, record quality, field definitions and usage rights.
- Mail and calendar provider, OAuth scopes and account eligibility.
- Social platforms and the official API permissions available to DaurComm.
- Human approval thresholds for emails, meetings and publishing.
- Actual effort baselines, loaded employee cost and the definition of realised savings.
- Retention, deletion, backup, hosting and data-residency requirements.

These are not reasons to weaken the product vision. They are controls that keep the implementation tied to the actual business instead of hard-coding guesses into the database or claiming benefits that have not been measured.

## 17. Product success statement

The platform will be successful when an authorised DaurComm team can take a client brief, verify its requirements, coordinate employees and deliverables, use relevant historical campaign and creator evidence, communicate and schedule safely, record outcomes and produce a trusted report in one connected workflow.

The intended business result is a more informed, more consistent and more scalable agency operation: fewer hours lost to repeated administration, more reusable campaign knowledge, stronger delivery visibility and greater capacity for client work. The project will report those outcomes only after the pilot measures them.

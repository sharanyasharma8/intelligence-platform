# Delivery roadmap and exit criteria

## End goal

Deliver a secure, usable DaurComm pilot application that a small internal team can use to manage a real authorised campaign from brief intake through employee execution, creator recommendation and performance reporting.

The pilot must also provide employee workspaces, permission-controlled project access and calendar-based meeting scheduling.

The end goal is not a collection of disconnected dashboards. It is one working campaign lifecycle backed by trusted historical data.

## Scope priorities

### Must be in the pilot
- Employee identity, roles and project-level access.
- Employee workspace, projects, tasks and team visibility.
- Client, brand and campaign records.
- Document upload, structured brief extraction and human verification.
- Missing-information detection and controlled email follow-up.
- Calendar availability and meeting scheduling.
- Historical data import with quality reports and provenance.
- Historical campaign search and explainable creator recommendations.
- Campaign deliverables, outcomes and report generation.
- Local-first deployment with repeatable setup and backup/restore instructions.

### Included after the core pilot is stable
- Advanced predictive campaign models.
- DaurComm social media trend monitoring and publishing.
- More external providers and social platforms.
- Automated client report distribution.
- Client-facing portal.

## Phase 0: Product discovery and data audit

**Goal:** Avoid building around assumptions.

Tasks:
- Map how DaurComm currently receives briefs, tracks work and communicates.
- Identify actual user roles, teams and access expectations.
- Inventory the available historical dataset: file types, folders, date coverage, campaign counts, creator-level data, cost fields, performance fields and missingness.
- Inspect a small authorised and redacted sample from each source type.
- Confirm email and calendar provider(s), OAuth permissions and account eligibility.
- Confirm DaurComm's preferred process for automatic email sending and approvals.
- Record current effort/time baselines and pilot success measures.
- Verify zero-out-of-pocket hosting options and any Akamai credit/account access.

**Exit criteria:**
- Approved workflow map.
- Data inventory and sample data dictionary.
- Agreed initial roles and access matrix.
- Confirmed provider/integration requirements.
- Accepted pilot definition and cost constraints.

## Phase 1: Application foundation and employee workspace

**Goal:** Establish secure, real persisted work management.

Tasks:
- Decompose frontend into route-based feature modules.
- Add authentication and session lifecycle.
- Add organisation, employee, team and role models.
- Add Alembic migrations and database test fixtures.
- Add project, project membership, task and assignment models.
- Implement backend authorisation for every project/task operation.
- Build employee and manager views backed by API data.
- Add activity history and reliable error/loading/empty states.

**Exit criteria:**
- A user can sign in and sign out.
- An administrator can create and deactivate employee accounts.
- A manager can create a project, add authorised members and assign tasks.
- An employee sees only permitted projects and assigned work.
- Permission tests demonstrate that another project's data cannot be accessed by changing an ID.
- Frontend and backend tests pass.

## Phase 2: Client, brand and campaign workspaces

**Goal:** Make marketing work a first-class part of operations.

### Current implementation status

The active employee-workspace branch now includes persisted client and brand records, campaign records linked to project workspaces, and tenant-aware read and write permissions. The frontend provides client/brand management, campaign listing and campaign detail screens.

The campaign workflow now includes deliverable records with an assigned project-member owner, format, quantity and due date. Assigned employees can start and submit work. Project owners and editors can approve a submission or request changes with a required comment. Each review is retained with reviewer identity, decision, comment and timestamp. Self-approval is blocked, and the project activity feed records creation, submission and review decisions.

Client contact records are now persisted beneath client accounts. Managers and administrators can add, update, deactivate and reactivate contacts, record preferred channel and language, and designate one active primary contact. Employees can read active contacts only when their project membership makes the client visible. The preference field is not consent or permission to send messages.

Campaign financials now include fixed-precision budget amounts and an append-only cost/credit ledger. Each entry records amount, currency, category, incurred date and optional invoice/source reference. Charges, credits, net spend and remaining budget are calculated by the API. A campaign uses one ledger currency, locked after the first entry; no foreign-exchange conversion is performed.

Phase 2 remains **in progress**. Versioned campaign metric definitions and source-linked observations are implemented as a baseline. Reconciled performance reporting, cross-platform aggregation, historical import provenance and formal metric QA remain outstanding. The ledger is an operational campaign tracker, not a replacement for formal accounting or invoicing. Activity history remains project-scoped; organisation-wide client/account audit history is still outstanding.


Tasks:
- Add client, brand and contact records. The contact directory and preference fields are implemented in the current branch.
- Add campaigns, campaign/project linkage and campaign stages.
- Extend deliverables with client-facing review/approval policies, attachments and versioned submissions.
- Add versioned metric definitions and source-linked campaign observations. (Implemented baseline.)
- Build reconciled performance reporting and controlled campaign-level KPI summaries.
- Build client and campaign workspaces.
- Store metric formula/unit versions alongside source references, coverage periods and attribution notes. (Implemented baseline.)

**Exit criteria:**
- A manager can create a client and brand.
- A campaign can be created and linked to its responsible project/workspace.
- Team members can manage deliverables according to their permissions.
- Budget and cost totals reconcile to their source records.

## Phase 3: Document intelligence and historical ingestion

**Goal:** Turn documents into trusted structured business data.

Tasks:
- Add secure document upload and storage abstraction.
- Add file validation, checksum and duplicate detection.
- Add parsers for PDF, DOCX, PPTX, XLSX and CSV.
- Add OCR/VLM fallback for scans and complex visual documents.
- Add schema-constrained extraction and source references.
- Add review/correction UI and immutable extraction history.
- Build historical import batches, staging, entity resolution and data-quality reporting.
- Normalise creator identities, platform accounts, campaigns and metric definitions.

**Exit criteria:**
- A brief can be uploaded and parsed into reviewable fields.
- Every extracted field has a source reference and status.
- Uncertain/conflicting values require review.
- Historical imports can be repeated without duplicate records.
- A data-quality report shows totals, missing fields, duplicates and unresolved matches.
- Original values and source files remain preserved.

## Phase 4: Communication and meeting automation

**Goal:** Remove repetitive coordination safely.

Tasks:
- Add Gmail or Microsoft Graph provider adapter based on DaurCom's environment.
- Associate incoming threads with client/campaign records.
- Add dynamic brief completeness rules.
- Add clarification email generation and approval/send policies.
- Add idempotent follow-ups and stop-on-reply behaviour.
- Add Google/Microsoft calendar adapter.
- Add free/busy search, required/optional attendees, time zones and meeting creation.
- Introduce Valkey, RQ, workers and transactional outbox together with these asynchronous workflows.
- Add audit records and failure/retry controls.

**Exit criteria:**
- Missing required brief information creates specific clarification requests.
- A permitted low-risk clarification can be sent once and is linked to the campaign.
- Incoming answers update a review queue rather than silently overriding records.
- A meeting suggestion is based on authorised free/busy data.
- Confirmed meetings are created once, with participants and provider event references.
- Failed integrations are visible and safely retryable.

## Phase 5: Marketing intelligence and creator recommendations

**Goal:** Make DaurComm's historical campaign experience searchable and useful.

Detailed scope, data boundaries, metric semantics, acceptance criteria and staged delivery are defined in the [marketing intelligence product specification](../product/marketing-intelligence.md), [data contract](../architecture/marketing-intelligence-data-contract.md) and [implementation plan](marketing-intelligence-implementation-plan.md). These documents are design-only; creator records, imports, attribution and recommendation features remain planned until implemented and tested.

Tasks:
- Build historical campaign and creator search.
- Add comparable-campaign retrieval.
- Add explainable, configurable creator ranking baseline.
- Include audience fit, niche, location, platform, historical performance, cost and reliability only where fields exist.
- Capture accepted, modified and rejected recommendations with reasons.
- Add historical benchmarking and verified campaign summaries.
- Evaluate ranking quality with marketer feedback and time-separated evaluation data.
- Add predictive models only if data volume and labels justify them.

**Exit criteria:**
- A strategist can enter a campaign brief and retrieve relevant historical campaigns.
- Creator shortlists show reasons, underlying sources and data freshness.
- Missing fields are handled explicitly rather than imputed without disclosure.
- Ranking is evaluated against an agreed baseline.
- No predicted values are presented as observed performance.

## Phase 6: Social content calendar and current trends

**Goal:** Support DaurComm's own social planning.

Tasks:
- Add social account connection and permission status.
- Add content calendar, drafts, assets, owners and approvals.
- Import permitted historical page insights.
- Generate topic, caption, format and hashtag suggestions.
- Integrate approved current trend sources with freshness timestamps.
- Add publishing only for supported official APIs and authorised account types.
- Add commercial audio/music usage checks where a reliable source exists.

**Exit criteria:**
- A team member can plan and approve a content calendar item.
- Suggestions are linked to brand context and/or current source evidence.
- Trend suggestions have a last-checked date.
- Publishing is only enabled when the provider authorises the operation.

## Phase 7: Pilot hardening and Akamai deployment option

**Goal:** Make the application dependable for a real pilot.

Tasks:
- Complete security and permission review.
- Test backup and restore.
- Add structured application and worker logs with correlation IDs.
- Add API rate limits, timeouts and health checks.
- Run data import, concurrency and performance tests.
- Run dependency/container vulnerability checks.
- Prepare user onboarding and operational runbooks.
- Validate Terraform and deployment configuration.
- Deploy to Akamai only if confirmed credits or authorised funding cover all billable resources.

**Exit criteria:**
- The primary campaign workflow is demonstrated end to end with authorised DaurComm data.
- No cross-project or cross-client access failures in the security test suite.
- Backup restoration is demonstrated.
- CI passes for backend, frontend, integrations and container builds.
- Cloud costs, if any, have an approved zero-out-of-pocket funding source.
- DaurComm users can complete the agreed pilot workflows without developer intervention.

## Delivery discipline

- Every milestone is a working vertical slice, not a UI-only preview.
- Do not start the next milestone while the current milestone's exit criteria are unmet.
- Do not add features because they look impressive; tie each feature to a user workflow and a measurable outcome.
- Keep one active product milestone and one pull request per coherent feature.
- Keep the main branch deployable.
- No actual company data in this public repository. Make it private before importing any confidential material.

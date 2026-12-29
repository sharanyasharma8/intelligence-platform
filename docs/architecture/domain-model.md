# Domain model and data contract direction

This document separates the initial persisted schema from the wider target domain. Client, brand, campaign, client-contact, campaign metric definition and campaign metric observation tables are implemented in the active development branch. Contact preferences do not represent consent or authorisation to send messages. Metric definitions are versioned and immutable through the application API; observations are append-only and retain their definition version, unit, coverage period and source reference. The current observation ledger does not reconcile sources or aggregate values across units/versions. Ingestion and intelligence concepts remain design direction and must be confirmed with DaurComm before they are migrated. Campaign deliverables, reviews and the initial campaign finance ledger are also implemented.

The proposed creator, platform-account, source-import, creator-level performance, attribution and experiment entities are specified separately in the [marketing intelligence data contract](marketing-intelligence-data-contract.md). They are not part of the current persisted schema.

## Organisation and access

| Concept | Key information |
|---|---|
| Organisation | DaurComm workspace and organisation settings |
| User | Login identity, status and authentication metadata |
| Employee profile | Team, title, manager, working preferences |
| Role | Organisation-level permission bundle |
| Role assignment | User-to-role relationship and scope |
| Project membership | User, project, membership role and access status |
| Audit event | Actor, action, target, time, result and correlation ID |

Use one organisation for the first release. Keep client data partitioned by explicit client/project relationships and authorisation rules. Do not build generic multi-tenant SaaS tenancy until there is a real requirement.

## Client and work management

| Concept | Key information |
|---|---|
| Client | Organisation-scoped account name, industry, website and creating employee |
| Brand | Client-owned identity, category and website; organisation scope inherited and enforced through the client relationship |
| Contact (implemented baseline) | Client-scoped name, job title, email/phone, preferred channel/language, internal notes, active status, creator/updater and one active primary contact |
| Project | General work container, owner, status and dates |
| Project membership | Project access and responsibilities |
| Task | Title, description, status, priority, due date and project |
| Task assignment | One or more assigned employees and assignment role |
| Comment/activity | Discussion and auditable project updates |

A task can optionally reference a campaign or deliverable. Task assignment is many-to-many so shared work is represented accurately. Deliverables are separate campaign outputs with one accountable owner. The assigned owner submits the work; a different project owner/editor records the review decision. Review history is retained instead of overwriting earlier decisions. The campaign ledger uses one currency per campaign and does not perform FX conversion or formal accounting reconciliation.

## Campaign and creator management

| Concept | Key information |
|---|---|
| Campaign (implemented baseline) | Organisation, required client, optional brand owned by that client, required project workspace, engagement type, objective, date range, lifecycle status, budget amount and ledger currency |
| Campaign metric definition (implemented baseline) | Organisation-scoped code/version, name, platform, unit, formula/definition notes and creator; contract changes create a new version |
| Campaign requirement | Required field, value, source, status and validation |
| Creator | Stable identity and known profile information |
| Creator platform account | Platform, handle, canonical URL and verification date |
| Creator snapshot | Timestamped follower/audience/engagement observations and source |
| Campaign participation | Campaign/creator link, shortlist/selected status, fee and terms |
| Deliverable (implemented baseline) | Campaign, project, active project-member owner, type/format, quantity, due date and workflow status |
| Deliverable review (implemented baseline) | Reviewer, approved/changes-requested decision, comment and timestamp; append-only through the API |
| Deliverable (target extension) | File versions, client approval stages, publication references and evidence attachments |
| Campaign cost (implemented baseline) | Positive decimal amount, campaign currency, charge/credit type, category, incurred date, optional source reference and creator; no update/delete API |
| Campaign cost (target extension) | Invoice attachment, approval routing, accounting export and external reconciliation |
| Campaign performance observation (implemented baseline) | Campaign/project/organisation, immutable metric-definition version, decimal value, reporting period, source name/reference, optional snapshot date, attribution notes and recorder; append-only through API |

Creator identity and platform accounts must be separate: one creator can have multiple channels and handles can change over time.

## Documents and ingestion

| Concept | Key information |
|---|---|
| Source file | Storage key, checksum, MIME type, size, uploader, source and access classification |
| File version | Immutable file/version relationship |
| Ingestion batch | Import source, start/end status, counts and errors |
| Extraction run | Parser/model version, timestamp and status |
| Extracted field candidate | Field name, raw value, normalised value, confidence and source location |
| Review decision | Reviewer, accepted/rejected/corrected state and timestamp |
| Data-quality finding | Rule, severity, affected record and resolution |

An extracted field is a candidate until validated. It must not silently overwrite the canonical business record.

## Communications and scheduling

| Concept | Key information |
|---|---|
| Integration connection | Provider, connected user, scopes and encrypted credentials reference |
| Email thread | Provider thread ID, participants and relevant client/project/campaign context |
| Email message | Provider message ID, headers, direction, timestamp and processing state |
| Automation rule | Trigger, conditions, permitted action, approval level and limits |
| Automation execution | Rule version, input references, idempotency key, result and audit link |
| Meeting request | Duration, time range, timezone, required and optional attendees |
| Meeting | Provider event reference, organiser, selected time and status |
| Meeting participant | User, attendance role and response status |

Do not store a user's full calendar event history. Query free/busy data only with permission and retain the minimum booking metadata needed for the application.

## Social content and analytics

| Concept | Key information |
|---|---|
| Social account | Platform, DaurComm account, connection and permissions |
| Content item | Topic, caption, format, owner, status and intended date |
| Content asset | Media reference, rights/usage metadata and version |
| Publishing attempt | Provider response, status and idempotency key |
| Content metric | Metric definition, value, observation time and source |
| Trend observation | Source, observed time, topic/audio reference, freshness and permitted usage notes |

A trend observation is time-sensitive and must carry a last-checked timestamp. Historical performance is not proof of current trend status.

## Marketing intelligence and recommendations

| Concept | Key information |
|---|---|
| Metric definition | Name, platform, formula/version, unit and comparability notes |
| Recommendation run | Campaign context, data cutoff, ranking/model version and generation status |
| Recommendation candidate | Candidate creator/strategy, score, reasons and source evidence |
| Recommendation feedback | Accepted, modified or rejected state and reason |
| Outcome evaluation | Observed result and evaluation method |

Recommendations must be reproducible enough to explain why a candidate appeared and which historical observations contributed.

## Core data invariants

1. All money values include currency and source.
2. All time values are timezone-aware or explicitly date-only.
3. Every imported observation identifies its source and import batch.
4. Every performance metric uses a versioned definition.
5. No source file is overwritten by an extraction result.
6. A task cannot be read or updated without project access.
7. Client-scoped retrieval applies access filters before semantic ranking.
8. External operations use idempotency and audit records.
9. Deleted or corrected source data leaves an audit trail according to the agreed retention policy.
10. Predictions and model-generated suggestions are clearly distinguished from observed facts.
11. Each campaign must belong to one client and one project in the same organisation. An optional brand must belong to that campaign's client. Campaign access is inherited from the linked project, with organisation administrators retaining administrative visibility.

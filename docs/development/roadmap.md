# Implementation roadmap

This roadmap is provisional until DaurComm's workflows, data inventory and integration access are verified.

## Foundation (current slice)

- [x] Repository structure and project conventions
- [x] React/TypeScript application shell with truthful empty states
- [x] FastAPI application and liveness/readiness endpoints
- [x] Local PostgreSQL and Valkey composition
- [x] Initial CI checks
- [ ] Verify local Docker build and CI results

## Milestone 1: Identity and employee workspace

- Authentication and session lifecycle
- Organisation, employee and team records
- Roles and permission policies
- Projects and project memberships
- Tasks, assignments and activity history
- Employee and manager dashboards
- Backend and frontend permission tests

## Milestone 2: Client and campaign workflows

- Clients, brands and contacts
- Campaign and project linkage
- Deliverables, milestones and approvals
- Budget and cost records
- Campaign workspace UI

## Milestone 3: Historical data foundation

- Inventory historical files and data owners
- Define canonical campaign and creator data contracts
- Build import templates and repeatable ingestion jobs
- Deduplication, entity resolution and data-quality reports
- Source provenance and human verification
- No model training until the data audit is complete

## Milestone 4: Document and communication automation

- Secure document storage and upload
- Parsing, OCR and structured extraction
- Brief completeness rules
- Email provider adapter and thread association
- Draft/review/send policies
- Calendar availability and event creation
- Durable jobs, retries and idempotency

## Milestone 5: Marketing intelligence

- Historical campaign search
- Creator database and comparable campaign retrieval
- Explainable creator ranking baseline
- Campaign and creator benchmarking
- Evidence-linked recommendations
- Model evaluation and time-based validation

## Milestone 6: DaurComm social content

- Content calendar and approval workflow
- Social account connections
- Permitted analytics imports
- Current trend sources and freshness checks
- Caption, hashtag and creative suggestions
- Publishing only where official APIs and account permissions permit

## Production readiness

- Threat modelling and security review
- Backup and restore test
- Observability and alerting
- Performance and load tests
- Dependency and container scanning
- Deployment runbook and cost controls

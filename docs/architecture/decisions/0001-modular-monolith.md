# ADR 0001: Start with a modular monolith

- Status: Accepted
- Date: 2026-12-27

## Context

The product has several connected domains: employee operations, clients, campaigns, documents, communications, marketing intelligence and social content. They share business entities and require consistent permissions and transactions.

Starting with independently deployed microservices would add operational complexity, deployment cost and distributed failure modes before the boundaries and workload are understood.

## Decision

Use one FastAPI application divided into domain modules, with separate background worker processes. Each module owns its routes, schemas, services, domain rules, repositories and tests. Cross-module interactions use explicit service interfaces and domain events.

Use PostgreSQL as the system of record. Use a transactional outbox for durable asynchronous work. Keep provider-specific integrations behind adapters.

## Consequences

Positive:
- One deployable API and simpler local development.
- Easier transactional consistency for related business records.
- Clear internal boundaries and testable business logic.
- Lower infrastructure and operational overhead.

Trade-offs:
- The codebase requires disciplined module boundaries.
- A failure in the shared API process can affect multiple modules.
- Worker workloads must be isolated from request handling.

Reconsider service extraction only when measured workload, independent scaling, deployment ownership or reliability requirements justify it.

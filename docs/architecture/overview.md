# Architecture overview

This file is a short entry point. The detailed design and product boundaries are maintained in the following documents:

- [Platform architecture and business impact blueprint](../platform-blueprint.md)\n- [Product brief and definition of done](../product/product-brief.md)
- [Target system architecture](target-architecture.md)
- [Domain model and data contracts](domain-model.md)
- [Foundation review](foundation-review.md)
- [Delivery roadmap and milestone exit criteria](../development/roadmap.md)
- [Security and data handling](../security/data-handling.md)
- [Akamai deployment and cost guardrails](akamai-deployment.md)
- [ADR 0001: Modular monolith](decisions/0001-modular-monolith.md)

## Current implementation

The initial branch contains a React/TypeScript workspace shell, a FastAPI application with health endpoints, PostgreSQL-backed local orchestration and initial CI.

Authentication, business records, migrations, authorisation, background workers, document processing, email/calendar integrations and marketing intelligence are not yet implemented.

## Architecture rule

Implement the agreed end-to-end campaign workflow in vertical slices. The API owns business rules and permissions; PostgreSQL owns business records; workers own long-running and retryable jobs; AI produces reviewable candidate information and evidence-backed recommendations. No module may bypass the access-control layer.

The local Docker stack is the default zero-cost development environment. Akamai deployment is optional and conditional on verified funding/credits. Infrastructure provisioning is never run automatically.

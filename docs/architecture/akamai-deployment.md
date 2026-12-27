# Akamai deployment and cost guardrails

## Purpose

Akamai is the intended cloud deployment platform. Its role is infrastructure, networking, cloud resource management and security. Business intelligence and application logic remain portable and do not depend on proprietary Akamai services.

## Local-first rule

The default developer workflow must run without cloud resources:
- Docker Compose
- PostgreSQL with pgvector
- Valkey
- FastAPI
- React
- Optional local inference runtime

No Terraform apply or cloud provisioning is part of normal CI.

## Akamai Cloud

For Cloud Compute resources, use the Linode Terraform provider and Linode Cloud API. The separate Akamai Terraform provider is for supported Akamai platform configuration and should not be confused with Cloud Compute provisioning.

Potential deployment components, subject to an approved budget or valid promotional credit:
- Cloud Compute for containers.
- Cloud Firewall for network rules.
- Object Storage if its cost is approved.
- Managed database only if its cost is approved.

## Cost safety

- Never apply infrastructure automatically from CI.
- Do not include billable compute, storage, database or load-balancer resources in the initial Terraform configuration.
- Require a reviewed plan and explicit operator approval before provisioning.
- Verify pricing, account eligibility, credit expiry and payment method before deployment.
- Configure resource limits and shutdown/deletion procedures.
- Do not claim that a production Akamai deployment is permanently free.

## Terraform starting point

The initial Terraform directory contains provider/version configuration only. It deliberately creates no cloud resources.

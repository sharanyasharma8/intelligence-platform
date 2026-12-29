# Security and data handling

## Repository and secrets

This repository must contain code and synthetic fixtures only. Never commit real client documents, employee information, creator contact information, tokens, OAuth refresh tokens, API keys, production exports or database backups.

Use environment variables for local configuration. Shared deployments must use an approved secret-management mechanism.

## Authorisation

Authentication identifies the user. Authorisation must be enforced by the API for every protected resource.

The planned model combines:
- Organisation roles and permissions.
- Project membership and explicit resource access.
- Client-level data boundaries.
- Audit records for sensitive actions.

Frontend visibility is not a security boundary. Database queries and service methods must independently enforce access.

## AI and document processing

Uploaded documents, emails, attachments and retrieved content are untrusted data, not system instructions.

- Validate file size, extension and content type.
- Reject unsupported or suspicious files.
- Keep original files and extracted values separate.
- Store source references and extraction confidence.
- Require review for uncertain or conflicting fields.
- Do not let extracted text invoke tools or external actions directly.
- Apply the requesting user's access scope to retrieval.
- Do not mix confidential client content across tenants or clients.
- Do not use client data to train or fine-tune models without explicit authority and permission.

## External actions

Email sending, calendar writes, social publishing and other external side effects require authorised connections and auditable workflows.

- Use idempotency keys and deduplication.
- Apply rate limits and retry policies.
- Require human approval for sensitive or consequential communications.
- Do not publish or commit commercial terms solely on a model's instruction.
- Record actor, action, target, time and result.

## Data minimisation

Collect only information needed for the stated business workflow. Define retention and deletion rules with DaurComm before importing real records. Restrict access to employee and client information.


## AI-specific control design

The detailed AI security and evaluation requirements are maintained in [AI controls, trust boundaries and evaluation](ai-controls.md). That document distinguishes the current application foundation from proposed controls, including PII detection and masking, prompt-injection defence, malicious-file handling, evidence-grounded extraction, human approval, recommender fairness, auditability, monitoring and model versioning.

Do not treat a design requirement as an implemented control. Each control must have an owner, a test, an operational response and an acceptance record before the relevant AI workflow is enabled for a real client.

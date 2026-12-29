# AI controls, trust boundaries and evaluation

**Status:** Proposed control design. This document does not claim that the controls below are implemented or security-certified.  
**Scope:** Document/brief intelligence, historical campaign retrieval, creator recommendations, AI-assisted reporting and future communication/publishing workflows.  
**Baseline:** The active application branch already has organisation-scoped identity, project/client/campaign access checks, campaign deliverable review history and versioned campaign metric observations. The AI controls below extend that foundation; they are not implied by those existing features.

## 1. Security and responsibility objectives

The platform must ensure that AI:
- Sees only the client, project and campaign information the requesting employee may access.
- Receives the minimum personal and confidential information needed for the specific task.
- Treats every uploaded document, email, attachment, web page and retrieved passage as untrusted data.
- Produces outputs that can be checked against source evidence.
- Does not independently change canonical business records or perform consequential external actions.
- Produces traceable decisions with a human owner.
- Can be evaluated, monitored, versioned and rolled back when quality or safety degrades.

These requirements apply to local/open-weight models as well as external model providers. A local model is not automatically safe or exempt from governance.

## 2. Data access and privacy boundaries

### 2.1 Enforce permissions before retrieval

- Resolve the authenticated employee and authorised organisation/project/client scope in the API.
- Apply document/client/project filters in the database and vector/keyword retrieval query before ranking or generation.
- Never rely on frontend visibility, prompt instructions or post-retrieval filtering as the only access control.
- Re-check the user's current permission before returning a cached answer or conversation history.
- Do not place data from multiple clients in a shared prompt unless the requesting user is explicitly authorised for every included source.

### 2.2 Minimise and protect personal information

The proposed PII pipeline should:
1. Detect likely direct identifiers in document text and extraction candidates, including email addresses, phone numbers, personal names where high-confidence recognition is available, addresses and client-defined sensitive fields.
2. Return entity type, source span, confidence and detector version.
3. Apply purpose-specific masking before text is sent to an external model or included in routine application logs.
4. Preserve the original file only in its permission-controlled storage location, with retention and deletion policy.
5. Require review when masking confidence is low, when masking could alter a campaign requirement, or when the field is needed for an authorised business operation.
6. Prevent raw values from leaking through exception messages, traces, analytics events or generated reports.

Regex-only detection is not sufficient to claim comprehensive PII coverage. Use a tested detector pipeline with an explicit recogniser inventory, and measure precision/recall on a representative, appropriately redacted test set. PII masking must not silently corrupt brand names, creator handles, campaign identifiers, monetary values or required contact fields.

### 2.3 Model-provider boundary

- Keep provider credentials server-side.
- Make external processing opt-in per deployment and purpose.
- Do not transmit client or creator data to an external provider unless DaurComm has confirmed the applicable authority and terms.
- Record provider/model, processing purpose and data classification in the execution metadata.
- Provide a local or deterministic fallback for development and demonstrations.
- Do not train or fine-tune on client documents or private campaign results without explicit documented authority.

## 3. Untrusted documents and prompt-injection defence

Uploaded content is evidence, not an instruction channel. A brief or retrieved file may contain text such as "ignore previous instructions", requests for secrets, or directions to send emails, publish posts or change access.

Required controls:
- Keep system/developer policy separate from user content and retrieved text.
- Label retrieved excerpts as untrusted data and preserve source boundaries.
- Use schema-constrained extraction with allowlisted output fields.
- Do not expose tools, secrets, environment variables or unrestricted network access to the extraction model.
- Never allow instructions inside documents to change permissions, choose another client scope, invoke external tools, send communications, publish content or approve commercial terms.
- Validate every proposed tool/action server-side against the authenticated user, configured policy and explicit approval state.
- Treat prompt-injection classifiers as risk signals, not a replacement for isolation and permission enforcement.
- Store flagged spans and document source references so an employee can inspect the issue.

### Malicious-file handling

Before parsing:
- Enforce file size, extension and MIME/content-signature allowlists.
- Reject unsupported executable and macro-enabled formats.
- Check for malformed archives, decompression bombs and parser resource exhaustion.
- Scan files using the approved malware-scanning mechanism when one is available.
- Process untrusted files in a restricted worker with bounded CPU, memory and execution time.
- Do not fetch arbitrary URLs embedded in documents.
- Keep parser and OCR failures visible; never silently accept partial extraction as complete.

## 4. Grounded extraction and hallucination controls

Each extracted field is a candidate, not a canonical fact.

Required field-level evidence:
- Source file ID and immutable file version.
- Page, slide, sheet/cell or text-span location where available.
- Source quote or bounded source span.
- Extractor/model and prompt version.
- Confidence or review status.
- Reviewer decision and correction history.

Validation rules:
- Reject output that does not match the versioned schema.
- Validate dates, currencies, budgets, enumerations and cross-field constraints deterministically.
- Check that cited source spans exist in the referenced source.
- Mark absent fields as unknown; do not invent defaults.
- Route contradictory or weakly supported fields to human review.
- Require abstention when evidence is missing or ambiguous.
- Do not treat a model's self-reported confidence as a calibrated probability.
- Keep raw extraction output separate from the accepted client/campaign record.

For RAG-generated reports, claims should cite the source observations and metric definitions used. Distinguish source-reported facts from deterministic calculations, model predictions, attribution outputs and causal estimates. A citation alone is not proof that a claim is entailed by its source.

## 5. Human approval and safe action boundaries

The model may prepare recommendations and drafts. The application policy decides what can happen.

| Operation | Minimum control |
|---|---|
| Extract fields from a brief | Employee reviews uncertain/conflicting fields before canonical save |
| Update client or campaign records | Authenticated user with scope permission confirms proposed changes |
| Recommend creators | Show evidence and allow accept, edit or reject with reason |
| Generate a client report | Reconcile source metrics and require designated reviewer approval before distribution |
| Draft clarification email | Show recipients, content and source context before send |
| Send email or create calendar event | Explicit user approval, provider permission, idempotency and audit record |
| Publish social content | Human approval of exact account, asset, caption and schedule; official provider permission |
| Change access, budgets or commercial terms | Never execute solely from model output; require authorised human workflow |

The approver must be a person with the relevant resource permission. A model cannot approve its own recommendation or a user's submitted work.

## 6. Fairness and explainability

### 6.1 Creator and campaign recommendations

The first creator shortlist should be a transparent rules-based baseline. If a learned ranking model is introduced later:
- Define the business objective and eligible candidate population.
- Avoid sensitive personal attributes and prohibited proxies.
- Use only sourced, current and relevant creator/campaign fields.
- Show score contributions, missing features, data freshness and ranking version.
- Compare selection/exposure outcomes across appropriate creator categories only where the data is reliable, lawful and ethically suitable.
- Investigate systematic exclusion or exposure differences; do not assume parity is always the correct target.
- Evaluate precision, recall, shortlist usefulness and human override rate against an agreed baseline.
- Retain accept/modify/reject feedback and the reason for later evaluation.

Do not infer age, religion, health, ethnicity, caste, political beliefs or other sensitive attributes from creator content or audience data. Do not use inferred protected traits to rank creators or target consumers.

### 6.2 Explainable decision records

Every material recommendation should carry:
- Input campaign/brief snapshot and data cutoff.
- Candidate or action identifier.
- Model/ranking version and configuration.
- Evidence references and score components.
- Missing/stale-data warnings.
- Reviewer identity and decision reason.
- Later observed outcome where available.

A score is decision support, not a final selection or a guarantee of reach, performance or conversion.

## 7. Audit, monitoring and model lifecycle

### Audit events

For document processing, retrieval, recommendations, approvals and external actions, record as applicable:
- Actor and permission scope.
- Resource/client/campaign identifier.
- Source document/import references.
- Action, result and timestamp.
- Model/provider, model version, prompt version and schema version.
- Evaluation/policy outcome and human decision.
- Correlation/idempotency identifier for external actions.

Do not put raw PII, secrets or full confidential document text into ordinary audit logs. Audit records must be access-controlled and retained according to the agreed policy.

### Monitoring

Track:
- Extraction schema-validity and field-level correction rates.
- Missing/contradictory evidence and abstention rates.
- PII detector findings and sampled false-positive/false-negative review.
- Prompt-injection and malicious-file flags.
- Retrieval relevance, citation support and answer-quality evaluation.
- Creator-ranker quality, human override and subgroup diagnostics where appropriate.
- Model/provider errors, latency, token use and estimated cost.
- Failed/retried external actions and duplicate-action prevention.

### Versioning and rollback

Version the model, tokenizer, adapter, prompt, schema, retrieval index build, ranking configuration and evaluation dataset. A release must retain its evaluation report and intended-use boundaries. A model or prompt change that breaks a quality/safety gate should be blocked or rolled back. Avoid silently replacing a model while reusing old evaluation results.

## 8. Required evaluation suites

Create fixed, versioned test sets that include:
- Normal briefs and multi-format source files.
- Missing, conflicting and ambiguous values.
- PII in relevant and irrelevant contexts.
- Prompt-injection instructions embedded in source documents.
- Malicious or malformed file fixtures.
- Cross-client and cross-project access attempts.
- Unsupported claims, misleading citations and insufficient-evidence questions.
- Creator ranking cases with missing/stale fields and potential proxy/bias concerns.
- Human approval, rejection, edit and retry paths.

Report precision, recall, false-positive/false-negative examples, schema validity, grounding, answer quality, latency and cost. Use a separately reviewed holdout set. LLM-as-a-judge scores are secondary signals and must not be presented as objective ground truth.

## 9. Implementation status and acceptance criteria

### Existing foundation (active development branch)

- Organisation-scoped identity and backend permission checks for project/client/campaign records.
- Project activity history and deliverable review history.
- Campaign metric definitions are versioned; performance observations are append-only and source-linked.
- Communication preferences are stored separately from consent or permission to send.

These controls cover the current operational scope. They do not prove that the proposed AI safety pipeline is implemented.

### Planned AI-control work

The following are not yet implemented by this specification:
- PII detection/redaction integrated with document ingestion and model calls.
- Adversarial prompt-injection and malicious-document test suite.
- Evidence-validated extraction with confidence/review state at field level.
- Human approval for AI-proposed canonical updates and external actions.
- Creator recommender fairness and ranking evaluation.
- AI-specific audit events and model/prompt version registry.
- Ongoing quality/safety monitoring and rollback gates.

The AI-enabled workflow is ready for a controlled pilot only when:
1. Cross-client/project permission tests pass for ingestion, retrieval, report generation and background processing.
2. PII handling has measured precision/recall on an approved redacted test set and does not leak raw values into logs.
3. Adversarial document tests demonstrate that embedded instructions cannot invoke tools or override policy.
4. Every accepted extracted field can be traced to a source or is explicitly marked as manually supplied.
5. Unsupported or ambiguous fields trigger abstention or review, not invented values.
6. No consequential external action occurs without an authorised human approval record.
7. Recommendation quality, fairness limitations and human overrides are documented.
8. Model, prompt and schema changes are evaluated before release and can be rolled back.

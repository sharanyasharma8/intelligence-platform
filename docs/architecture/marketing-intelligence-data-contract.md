# Marketing intelligence data contract

**Status:** Proposed data contract. No database migration is authorised by this document.  
**Baseline:** Reuse the client, campaign, deliverable, campaign-cost, versioned metric-definition and append-only campaign-metric-observation structures already present in the active development branch. Confirm the live schema before implementation.

## 1. Design rules

1. Keep creator identity separate from social platform accounts.
2. Preserve raw imports and original source files; canonical records are reviewed derivatives.
3. Store observations as time-bounded facts with source, unit, grain and definition.
4. Never overwrite history when a handle, metric definition, attribution rule or model changes.
5. Keep campaign-level, creator-level, content-level and client-account-level measures distinct.
6. Use the API's existing client/project permission rules for every read, write, import and search.
7. Predictions, attribution and causal estimates are different data products.
8. Prefer explicit relational foreign keys over polymorphic subject IDs where practical.

## 2. Existing operational baseline to reuse

The active development branch already contains these foundations:
- Organisation, employee, project and project-membership records.
- Client and client-owned brand records.
- Campaign records linked to a client and project, with optional client-owned brand.
- Deliverables and append-only review history.
- Fixed-precision campaign budget and an append-only cost/credit ledger.
- Organisation-scoped, versioned campaign metric definitions.
- Append-only campaign metric observations containing a definition version, value, reporting period, source name/reference, optional source snapshot date, attribution notes and recorder.

The current metric-observation interface displays individual source-linked observations. It does not yet reconcile imports, aggregate across incompatible definitions, provide creator-level observations or produce a validated campaign performance report. New work must not imply otherwise.

## 3. Proposed creator domain

### Creator

One stable internal identity for a creator, agency or production partner.

Candidate fields:
- id, organisation_id
- display_name
- creator_type (individual, collective, agency, production partner)
- primary_category and optional category tags
- location and languages only when relevant and sourced
- status (active, inactive, review_required)
- created_at, created_by, updated_at

Avoid storing sensitive personal attributes. Do not infer age, religion, health, ethnicity or other sensitive traits from profile content.

### Creator platform account

One platform presence belonging to a creator.

Candidate fields:
- id, organisation_id, creator_id
- platform
- handle, normalised_handle
- profile_url
- account_status
- verified_at, verification_source

Identity constraints should prevent accidental duplicates within the defined platform/handle scope while preserving handle history when a creator changes it. Account ownership or verification must not be inferred solely from a matching display name.

### Creator profile snapshot

An immutable observation of a platform account at a point in time.

Candidate fields:
- id, platform_account_id
- observed_at, source_snapshot_at
- source_name, source_reference, import_batch_id
- follower_count and other platform-specific numeric measures
- data_quality_status, reviewed_by, reviewed_at

Do not update an old snapshot to reflect today's follower count. Store a new snapshot.

### Creator audience snapshot

An optional extension for aggregate audience information that is explicitly available and permitted.

Candidate fields:
- id, platform_account_id
- observed_at, source_name, source_reference
- dimension_code, dimension_value
- share, denominator_count where supplied
- coverage_period, methodology_note

Store aggregate audience categories only when allowed by the source and client agreement. Do not infer or retain person-level audience attributes.

### Campaign creator participation

The campaign-to-creator relationship.

Candidate fields:
- id, campaign_id, creator_id, optional platform_account_id
- shortlist_status (candidate, shortlisted, approved, declined, contracted, completed)
- selection_reason, decision_actor, decision_at
- agreed_fee, currency_code, optional fee-source reference
- contract_or_order_reference where authorised
- created_at, updated_at

A creator may participate in multiple campaigns. A campaign may involve multiple creators. Fees and terms must not be inferred from public profile estimates.

### Creator content / publication

A published or submitted content item associated with a participation record.

Candidate fields:
- id, campaign_creator_participation_id
- content_type, platform_content_id, content_url
- published_at, content_status
- brand_guideline_review_status, disclosure_review_status
- usage_rights_reference, source_reference

Store only the content and usage information needed for the campaign. Publishing requires a separate approved provider workflow.

## 4. Performance observations and metric definitions

### Reuse the existing metric-definition registry

The existing versioned definition pattern should remain the authoritative source for metric code, platform, unit, formula/definition notes and version history.

Examples of candidate definitions include:
- impressions
- reach
- video_views
- engagements
- engagement_rate_by_reach
- link_clicks
- click_through_rate
- conversions
- attributed_revenue
- cost_per_view
- cost_per_engagement

Each definition must include a grain and denominator. Definitions that differ by platform or calculation must use distinct codes or versions, not one overloaded label.

### Campaign-level observation

Continue using the current campaign observation as the campaign aggregate. Extend import lineage only after inspecting the implemented table and API contract. Useful additional metadata may include:
- import_batch_id
- source_row_key
- source_file_checksum
- source_platform_account_id
- validation_status
- supersedes_observation_id for reviewed corrections without destructive updates

### Creator-level observation

If creator-level results are needed, implement a separate table that references the creator participation or platform account and a metric-definition version. Do not add an unvalidated generic subject_type/subject_id foreign-key shortcut.

Candidate fields:
- id, campaign_creator_participation_id
- metric_definition_id and version
- value, unit
- period_start, period_end, observed_at
- source_name, source_reference, import_batch_id
- validation_status, recorded_by

### Content-level observation

Only introduce a content-level observation where a post/reel/story can be identified and the source provides the relevant metric at that grain. It should reference a content item and metric-definition version. Do not allocate campaign totals across creators or content without an explicit allocation method.

## 5. Import and provenance entities

### Import batch

Tracks a reproducible import operation.

Candidate fields:
- id, organisation_id, client_id where scoped
- source_type, source_name, source_reference
- file_name, file_checksum, uploaded_by
- started_at, completed_at, status
- rows_read, rows_accepted, rows_rejected, rows_needing_review
- schema_version, mapping_version

### Staged row and validation finding

Raw input should be preserved separately from canonical values. Each staged row needs a stable source key where available, raw payload reference, row number or source location, parsed result and validation status.

Validation findings should identify:
- rule code and severity,
- affected import row or canonical record,
- field and rejected value,
- explanation,
- resolution state and reviewer.

Repeated imports of the same source should be idempotent. A corrected source should create a new import version and preserve the relationship to the previous batch.

## 6. Conversion and attribution model

Only implement event-level attribution when the source contains sufficiently reliable conversion and touchpoint data and its use is authorised.

### Conversion event

Candidate fields:
- id, organisation_id, client_id, optional campaign_id
- external_event_key
- event_type, event_at
- pseudonymous_subject_key (not raw contact details)
- value, currency_code
- source_name, source_reference, import_batch_id
- consent_or_authorised_use_reference where required

Do not store unnecessary raw personal identifiers in the analytics layer. Keep any permitted identity mapping in a separately permission-controlled system.

### Attribution touchpoint

Candidate fields:
- id, conversion_subject_key, campaign_id
- optional creator participation/content reference
- touchpoint_type (UTM click, coupon, referral, platform-reported, other)
- touchpoint_at, external_touchpoint_key
- source_name, source_reference, import_batch_id

### Attribution run and allocation

An attribution run must record:
- model name and version,
- attribution window and channel eligibility,
- data cutoff and input batch IDs,
- deduplication policy,
- code/version identifier,
- run time and reviewer.

An allocation links a conversion to one or more touchpoints with explicit weights. Weights must sum to one per conversion when the chosen method requires fractional allocation. First-touch and last-touch can be deterministic baselines where valid touchpoint history exists.

The resulting amount is attributed, not automatically incremental or causal. Reports must expose the model and window.

## 7. Experiment and causal-evaluation model

Where a client has an approved experiment:
- experiment: hypothesis, population, primary metric, guardrails, treatment, control, start/end dates, randomisation unit and analysis plan.
- experiment_assignment: pseudonymous unit key, group, assigned_at and assignment source.
- experiment_outcome: assignment reference, metric definition version, outcome window, value and source.
- experiment_analysis: analysis version, sample-ratio check, sample size, effect estimate, confidence interval, assumptions and reviewer.

The randomisation unit must match the interference risk and business design. Users or households should not be split into conflicting treatment groups when that would invalidate the experiment. A/B test output should include uncertainty and guardrails, not only a p-value.

Uplift modelling should be added only after treatment assignment and outcome coverage are reliable. A conversion-propensity model estimates who is likely to convert; an uplift model estimates who is more likely to convert because of treatment. They are not interchangeable.

## 8. Client-portfolio analytics

DaurComm's own client-account metrics need a separate contract and authorised business records:
- account start/end and contract status,
- service/retainer revenue and recognised period,
- direct delivery costs and allocation method,
- renewal and expansion events,
- lead source and qualification stage.

CLV must state whether it is historical gross revenue, contribution margin or a discounted/predicted lifetime value, and must state its horizon. Churn must define the event (contract termination, non-renewal, inactivity) and prediction window. Do not calculate client CLV from campaign ROAS or a short campaign observation window.

## 9. Data-quality and comparison rules

- Money values always include ISO currency; no implicit FX conversion.
- Dates and timestamps carry a timezone or explicit date-only meaning.
- Ratios retain numerator and denominator definitions.
- Reach and impressions are not interchangeable.
- Metrics from different platforms are not comparable unless a documented mapping exists.
- Missing values stay missing; they are not converted to zero unless zero is explicitly observed.
- Observations from different periods must not be added without a valid aggregation rule.
- A source correction creates a traceable superseding record rather than erasing history.
- Profile and audience snapshots retain observation freshness.
- Creator identity merges require review when evidence is ambiguous.
- Every model output identifies its training data cutoff, model/version, feature contract and evaluation population.

## 10. Access, privacy and retention

- Enforce organisation, client and project access before filtering, retrieval, ranking or aggregation.
- Do not place confidential client documents or creator contact data in a public repository or test fixture.
- Keep PII separate from analytical feature tables; use pseudonymous keys where possible.
- Do not use client data to train or fine-tune a model without documented authority and the applicable client permission.
- Record purpose, source, permission and retention period before importing real data.
- Define deletion and correction propagation across raw, staged, canonical, vector and report data before production use.

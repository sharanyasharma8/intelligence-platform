# Marketing intelligence and creator operations

**Status:** Proposed product specification. The concepts in this document are design scope, not shipped functionality.  
**Depends on:** The client, campaign, deliverable, campaign-finance and versioned metric-observation baseline in the active identity/project-workspace development branch.  
**Primary users:** DaurComm campaign managers, creator operations, strategists, account servicing and analytics/reporting.

## 1. Product objective

Give DaurComm a reliable way to move from a client brief to a researched creator shortlist, an executed campaign and a defensible performance report. The module should turn historical campaign and creator information into reusable evidence without presenting incomplete or model-generated information as fact.

This is a marketing-agency operating capability, not a generic social-media dashboard. Its centre is the relationship between a client, brand, campaign, creator, agreed deliverables, campaign spend and observed outcomes.

## 2. Keep three analytical problems separate

The data model and reports must distinguish three different subjects. They may share infrastructure, but they must not be mixed into one ambiguous "customer analytics" model.

### 2.1 Client campaign analytics

This describes work DaurComm performs for a client brand.

Examples:
- Campaign objective, target audience, platform, geography, content format and campaign period.
- Creator selection, agreed fee, deliverables and publication records.
- Views, reach, impressions, engagements, clicks, leads, conversions and attributed revenue when those measures are available.
- Campaign spend, cost per view, cost per engagement, cost per acquisition and return measures.
- Comparisons with campaigns that have sufficiently similar objectives, platforms, definitions and reporting windows.

### 2.2 Creator intelligence

This describes creators and their platform accounts.

Examples:
- Creator identity and category/niche.
- Platform handles and profile URLs.
- Timestamped follower and audience observations.
- Historical participation in DaurComm campaigns.
- Agreed fees, delivered content, timeliness and observed outcomes.
- Source-backed creator fit for a new brief.

A creator is a person or business identity; a platform account is one channel associated with that identity. Handles can change and one creator can operate multiple accounts. Never use a handle as the permanent creator identity.

### 2.3 DaurComm's own client-portfolio analytics

This describes DaurComm's relationship with its own client accounts, not the end consumers of a client brand.

Potential later analyses:
- Client/account segmentation.
- Account retention and churn-risk indicators.
- Account lifetime value and contribution margin.
- Lead conversion and account expansion propensity.

These analyses require DaurComm's authorised account, contract, revenue and servicing-cost history. They must not be inferred from a brand's campaign metrics.

### 2.4 Client audience decision science

Consumer segmentation, conversion prediction, customer lifetime value, churn and uplift for an advertiser require that advertiser's authorised first-party data and a clearly defined customer/entity key. These are optional client-specific engagements, not assumptions that DaurComm possesses a shared consumer-level dataset.

## 3. Core workflows

### Workflow A: Build a creator shortlist

1. A campaign manager opens a campaign whose client, brand, objective, audience, platform, geography, budget and dates have been reviewed.
2. The user searches the creator registry using structured filters.
3. The system retrieves creator identities, relevant platform accounts, fresh profile snapshots and historical campaign participation that the user is authorised to see.
4. A transparent baseline ranks candidates using only available, sufficiently recent fields.
5. Each candidate shows match reasons, source observations, observation dates, missing fields and the ranking version.
6. The user accepts, edits or rejects the shortlist and records a reason.
7. Selected creators are linked to the campaign and receive planned deliverables through the existing campaign workflow.

The first ranking version should be rules-based and inspectable. Do not introduce an opaque learned ranker before there are enough reviewed decisions and outcome labels to evaluate it.

### Workflow B: Record and report a campaign

1. A campaign owner records creator participation, deliverables, publication references and campaign costs.
2. Performance data is imported from an authorised platform export, analytics export, approved API or reviewed manual source.
3. Each imported row is staged, validated and linked to a campaign, creator/account, content item and metric definition where possible.
4. The system reports duplicates, missing periods, incompatible units, unmapped entities and reconciliation differences.
5. Accepted observations are saved with their source and reporting period.
6. The report distinguishes platform-reported, manually reported, calculated and attributed measures.
7. A reviewer approves the report before client distribution.

### Workflow C: Evaluate campaign incrementality

1. A campaign owner records the hypothesis, primary metric, eligible population, treatment, control and planned analysis before results are examined.
2. The experiment records assignment and outcome data with a stable experiment identifier.
3. The analysis checks sample-ratio mismatch, missing outcomes, sample size, confidence intervals and practical effect size.
4. Uplift is reported only when the experiment design supports a causal interpretation.
5. The final record includes limitations, guardrails and reviewer approval.

An observational comparison or propensity model is not a substitute for randomised treatment assignment. If randomisation is not possible, the report must name the quasi-experimental assumptions and avoid claiming proven incrementality.

## 4. Capability scope

### 4.1 Creator registry and profile evidence

- Stable internal creator record.
- One-to-many platform account relationships.
- Verified profile URL, handle, platform and verification date.
- Timestamped snapshots for follower count and other platform-defined profile metrics.
- Optional aggregate audience attributes only when sourced, permitted and sufficiently aggregated.
- Historical campaign participation, fees, deliverable completion and outcome observations.
- Duplicate-candidate detection with human resolution for ambiguous identity matches.

Do not scrape platforms in violation of their terms. The first import paths should be approved CSV/XLSX exports and authorised API integrations. A public profile URL is not proof that every metric on the profile is verified.

### 4.2 Campaign measurement

Use the existing versioned campaign metric definition and append-only observation pattern as the baseline. Extend it only where the current campaign-level observation cannot represent a required grain, such as creator-level or content-level results.

Every metric must have:
- A stable code and definition version.
- Unit, formula and source/platform context.
- A documented grain and denominator.
- A reporting period and observation timestamp.
- A source reference and import lineage.
- A comparability rule and known limitations.

### 4.3 Attribution

Support clearly labelled attribution methods where evidence exists:
- UTM/click identifier attribution.
- Creator-specific coupon or referral code attribution.
- Platform-reported attribution imported from an authorised source.
- Explicitly configured rule-based attribution, such as first-touch or last-touch, when the required touchpoint history is available.

An attribution result is not automatically causal. The UI must say "attributed" and display the model, window, source and data cutoff. It must not call attributed conversions incremental conversions unless a valid experiment or causal design supports that conclusion.

### 4.4 Decision science and optimisation

The platform may support:
- Segmentation for campaign audiences or DaurComm client accounts, with the entity type stated.
- Conversion propensity models with time-based validation and probability calibration.
- Customer lifetime value estimates with a stated horizon and revenue/cost definition.
- Churn or retention models with an explicit churn event and prediction window.
- A/B testing with sample-size planning, randomisation checks, uncertainty intervals and guardrail metrics.
- Uplift modelling when treatment/control data supports it.
- Campaign budget and creator-mix scenario analysis.

Marketing Mix Modelling remains a separate aggregate decision-science method. The MMM Decision Lab repository is the research implementation for Bayesian channel contribution, response curves and constrained budget allocation. DaurComm should store reviewed outputs or scenario references when useful; it should not silently duplicate the MMM engine or claim that its current campaign ledger is an MMM model.

## 5. Metric semantics

The following are candidate metrics, not a universal formula list. Each platform and client contract may define them differently.

| Metric | Required interpretation |
|---|---|
| Impressions | Platform-reported served/display count; not unique people |
| Reach | Platform-defined estimated unique accounts/people; not additive across platforms without a deduplication method |
| Views | Platform-specific qualifying video/content views; retain the source definition |
| Engagements | Sum of explicitly selected interactions; disclose included actions |
| Engagement rate | Engagements divided by a named denominator such as reach, impressions or views |
| Click-through rate | Clicks divided by the documented impression denominator |
| Conversions | Events that satisfy a named conversion definition |
| Attributed conversions | Conversions assigned by a named attribution method and window |
| Incremental conversions | Estimated causal difference against a valid counterfactual |
| CPV / CPE / CPM | Cost divided by the corresponding view / engagement / thousand-impression denominator |
| ROAS | Attributed or incremental revenue divided by defined advertising spend; state which numerator is used |

Never compare two values simply because they share a display label. Unit, platform, definition version, denominator, reporting window and attribution method must be compatible.

## 6. Decision and evidence labels

Every output shown in a campaign report or recommendation must be identifiable as one of the following:

- **Observed:** Imported or manually recorded from a named source.
- **Calculated:** Deterministically derived from identified observations and a published formula.
- **Attributed:** Assigned to a campaign or creator by a named attribution rule/model.
- **Predicted:** Produced by a statistical or machine-learning model.
- **Causal estimate:** Estimated from a declared experimental or quasi-experimental design.

A predicted conversion probability must not be shown as an observed conversion. An attributed sale must not be described as incremental lift. A modelled ROI must not be reported as realised finance.

## 7. First useful marketing-intelligence release

Build on the existing client, campaign, deliverable, campaign-cost and metric-observation baseline.

The first useful release should include:
1. Creator and platform-account registry.
2. CSV/XLSX import for creator profiles and campaign performance exports.
3. Staging, validation, duplicate detection and import reconciliation.
4. Source-linked creator snapshots and campaign/creator participation.
5. Creator search and transparent rules-based shortlist.
6. Campaign metric observations at compatible grains.
7. A campaign performance view showing cost, observations, coverage and data-quality warnings.
8. Recommendation feedback and audit history.

Do not include predictive creator ranking, consumer-level CLV/churn or automated budget recommendations in this first release. These depend on validated data and a measured baseline.

## 8. Acceptance criteria

The first release is accepted only when:
- A creator can have multiple platform accounts without duplicate identity records being silently merged.
- Each imported profile/performance observation has a source, timestamp or reporting period and import batch.
- Re-running the same import is idempotent.
- Ambiguous creator matches are queued for review.
- Campaign and creator data is restricted by the campaign's client/project access policy.
- A creator shortlist explains each score and shows the underlying observations and their age.
- Missing fields do not receive invented defaults or silently improve a candidate's score.
- Metric comparisons reject incompatible units, definitions, platforms or periods unless an explicit conversion/comparability rule exists.
- Attribution reports name the model and window and never imply causality by default.
- All recommendations and material edits are auditable.
- Synthetic demonstration data is labelled as synthetic and cannot be confused with actual DaurComm results.

## 9. Explicit non-goals

- Scraping private or restricted social data.
- Guaranteeing creator reach, views, engagement or conversions.
- Automatically contacting or contracting creators.
- Automatically publishing content.
- Treating a model score as a final creator-selection decision.
- Treating attribution as causation.
- Training client-specific models on data without documented authority.
- Claiming campaign ROI improvements or time savings before a measured pilot.


## AI safety and governance

The AI-enabled campaign workflow must comply with the [AI controls, trust boundaries and evaluation specification](../security/ai-controls.md). In particular, creator rankings must be explainable and source-backed; brief extraction must preserve field-level evidence and support abstention; client data must be permission-filtered before retrieval; and external actions must remain approval-controlled.

The AI controls specification is design-only. Its PII, adversarial-document, fairness, audit and model-monitoring controls are not currently claimed as shipped functionality.


## Independent model-adaptation research

The [CampaignBrief Adaptation Lab](../../research/campaignbrief-adaptation-lab/README.md) is a self-contained research package for comparing deterministic extraction, zero-shot and few-shot prompting, RAG, SFT with LoRA, QLoRA and combined RAG-plus-adapter approaches. It uses synthetic examples by default and is not a runtime dependency of the DaurComm application.

The lab must use campaign-group-disjoint train/validation/test partitions, preserve source evidence in gold annotations and report schema validity, field-level quality, robustness, latency, resource use and cost. Fine-tuning results must be measured on a reviewed holdout before any adapter is considered for integration.

# Marketing intelligence implementation plan

**Status:** Proposed delivery plan; no feature is considered implemented by virtue of appearing here.  
**Base:** Build on the client, campaign, deliverable, cost-ledger and metric-observation work in the active identity/project-workspace branch.

## 1. Delivery outcome

Prove one connected marketing workflow:

**Verified campaign context → creator discovery and shortlist → creator/campaign execution → source-linked performance import → reconciled report → measurable learning.**

The first release should make historical creator and campaign information useful. Predictive decision science follows only when the underlying data and evaluation design are sufficient.

## 2. Prerequisites

Before importing DaurComm or client data:
- Confirm DaurComm's authority to use each historical campaign, creator, audience and performance dataset.
- Inventory file types, reporting periods, source platforms, creator identifiers, metric definitions, currencies and missingness.
- Confirm whether data describes DaurComm's own clients, an advertiser's end customers or campaign-level outcomes.
- Define access rules for client documents, creator contact details, costs and campaign performance.
- Make the repository private before any confidential company data or credentials are introduced.
- Record a measured baseline for time spent on creator research, report preparation and campaign coordination.

If no authorised historical data is available, use clearly labelled synthetic fixtures for engineering tests. Synthetic data can validate workflows but cannot establish business performance, predictive lift or realised cost savings.

## 3. Milestones

### M0. Data discovery and metric contract

**Deliverables**
- Source inventory and permission register.
- Creator and platform-account identity rules.
- Metric dictionary with grain, unit, formula, denominator, source and reporting period.
- Import mapping for one representative creator export and one campaign-performance export.
- Client/project access matrix.

**Exit criteria**
- Every required field has a source and owner.
- Ambiguous identities and metric definitions are listed rather than guessed.
- One test import can be validated without writing canonical records.

### M1. Creator registry and participation

**Deliverables**
- Creator record and platform-account relationship.
- Timestamped profile snapshots.
- Campaign-to-creator participation and agreed fee/currency.
- Search/filter API and initial UI.
- CSV/XLSX import with batch lineage, duplicate detection and review queue.

**Exit criteria**
- One creator can hold multiple platform accounts.
- Repeated imports are idempotent.
- Ambiguous identity matches require human resolution.
- Client/project access is enforced on every query.
- No scraped or invented profile metrics are inserted.

### M2. Campaign performance ingestion and reporting

**Deliverables**
- Reuse existing versioned metric definitions and campaign observations.
- Performance import batch, row staging, mapping and validation report.
- Campaign and creator-level observations only at grains supplied by the source.
- Reconciliation of accepted, rejected, duplicate and unmapped records.
- Campaign report with budget, ledger spend, metric observations, coverage and caveats.

**Exit criteria**
- Observations retain source, reporting period, unit and definition version.
- Totals reconcile to the imported source for the declared grain.
- Incompatible metrics cannot be combined silently.
- Missing periods and missing denominators are visible.
- Report distinguishes observed, calculated and attributed measures.

### M3. Creator shortlist and recommendation feedback

**Deliverables**
- Configurable rules-based ranking baseline.
- Filters for niche/category, platform, location, audience fit, budget and availability where verified fields exist.
- Candidate score decomposition and source links.
- Missing-data and stale-data penalties or exclusions that are documented.
- Accept/modify/reject feedback with user and reason.
- Ranking version and data cutoff on every shortlist run.

**Exit criteria**
- A strategist can reproduce the shortlist from the same input snapshot and ranking version.
- Every score can be explained.
- No creator is recommended from unsupported or stale metrics without a visible warning.
- Marketer review is captured for later evaluation.

### M4. Attribution and conversion measurement

**Prerequisites:** authorised conversion event data, reliable identifiers, UTM/coupon/referral coverage and a documented measurement window.

**Deliverables**
- Pseudonymous conversion-event ingestion.
- Campaign/creator/content touchpoint mapping.
- A clearly defined first-touch or last-touch baseline, followed by other models only when justified.
- Attribution run records with model/version, window, input cut-off and allocation.
- Duplicate conversion detection and reconciliation.

**Exit criteria**
- Attribution output can be traced to a conversion and its evidence.
- Weights follow the declared model.
- Reports say attributed conversions/revenue, not incremental conversions/revenue.
- Missing or unmatchable touchpoints are reported.

### M5. Experiments and predictive decision science

Do not start with a collection of models. Begin with well-defined business decisions and a data-readiness gate.

Potential use cases:
- Campaign audience segmentation.
- Conversion propensity.
- Client/account segmentation for DaurComm's own portfolio.
- Client retention/churn-risk prediction.
- CLV estimation.
- A/B testing and experiment analysis.
- Uplift modelling.
- Campaign budget or creator-mix scenario analysis.

**Model/data gates**
- Define the prediction or treatment-effect target, unit of analysis and business action.
- Demonstrate label quality, time coverage, representativeness and sufficient positive outcomes.
- Use entity-aware and time-based splits to prevent leakage.
- Compare against a transparent statistical or rules-based baseline.
- Report calibration and decision-threshold trade-offs for propensity models.
- For uplift, use valid treatment/control assignment or a defensible causal design.
- Evaluate subgroup performance, stability and fairness where relevant.
- Version training data, features, model, threshold and evaluation report.
- Keep human approval for consequential targeting and client recommendations.

**Exit criteria**
- A model is shipped only if it improves a defined decision over its baseline on an untouched evaluation population.
- Model limitations and intended-use boundaries are documented.
- Prediction outputs are visibly labelled as predictions.
- Drift and quality monitoring have an owner and response process.

### M6. Reporting, adoption and operating measurement

**Deliverables**
- Campaign report assembled from reconciled observations.
- Creator comparison and campaign history.
- Report review/approval and export.
- Operational usage metrics for import quality, report preparation time and shortlist effort.
- Before/after pilot measurement using comparable campaign types.

**Exit criteria**
- A DaurComm user can complete the workflow without manual database intervention.
- Report values can be traced to source records and definitions.
- Time-saving claims use measured employee effort and sample sizes.
- No modelled capacity value is described as realised cash savings without financial evidence.

## 4. First vertical slice

The first integrated marketing slice should be narrower than the full platform:

1. Select an existing client and campaign workspace.
2. Add a small, authorised creator export.
3. Validate creator identities and platform accounts.
4. Review the imported profile snapshots.
5. Filter creators against campaign requirements.
6. Produce an explainable shortlist.
7. Select creators and create their campaign participation records.
8. Assign deliverables using the existing deliverable workflow.
9. Import one authorised campaign-performance export.
10. Reconcile metrics and show a source-linked campaign report.

This proves a real business workflow while avoiding premature email sending, social publishing, predictive ranking and consumer-level modelling.

Brief extraction can feed the campaign requirements once the document-intelligence milestone is implemented. Until then, campaign requirements may be entered and verified through the existing campaign workspace.

## 5. How this connects to the other portfolio projects

These are complementary projects, not modules that should be copied wholesale into DaurComm.

| Existing project | Reusable evidence or pattern |
|---|---|
| MMM Decision Lab | Aggregate channel contribution, response curves, budget constraints, Bayesian diagnostics and decision-use caveats |
| CommerceIQ Analytics | SQL marts, customer cohorts/RFM, metric contracts, funnel analysis, experiment design and data-quality checks |
| Enterprise RAG | Document parsing, hybrid retrieval, citations, evaluation, observability and async ingestion |
| CreditGuard | Model governance, subgroup analysis, explainability, uncertainty, findings and explicit use boundaries |
| CampaignBrief Adaptation Lab (planned separate project) | Prompting/RAG/SFT/LoRA/QLoRA comparison for structured brief extraction |

Do not import one project's dataset into another or claim that results transfer across datasets. Reuse implementation patterns and clearly documented methods.

## 6. Release discipline

- Keep this design separate from shipped-feature claims.
- Use one coherent pull request per milestone.
- Add migrations only after the relevant source and access rules are reviewed.
- Add tests for tenant/client/project isolation, not just happy-path CRUD.
- Preserve raw imports and create reproducible clean-room fixtures.
- Keep synthetic records visibly labelled.
- No external email, calendar or social publishing action is enabled without a separate approved integration and idempotency policy.
- No paid cloud or model service is required for local development.

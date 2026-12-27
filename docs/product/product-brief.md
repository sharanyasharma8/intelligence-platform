# Product brief and end goal

## Product goal

Deliver a secure, usable internal operations and marketing-intelligence platform that DaurComm can pilot with its own team and authorised campaign data.

The platform should connect how DaurComm organises work with how it plans, executes and measures marketing campaigns. It is not intended to be a generic HRMS, a replacement for every existing business tool, or an autonomous AI agent.

## Target users

- **Employees:** See their own assigned work, relevant projects, deadlines, meetings and approvals.
- **Project and campaign owners:** Coordinate teams, clients, deliverables, documents and communications for the work they own.
- **Managers:** See authorised team and campaign status, workload, risks, budgets and business outcomes.
- **Marketing strategists:** Search historical campaign knowledge and evaluate evidence-backed creator and campaign recommendations.
- **Administrators:** Manage accounts, access policies and approved integrations.

The first release is an internal DaurComm application. A client-facing portal is not part of the initial goal.

## Business capabilities

### 1. Employee workspace and operations

- Personal dashboard for assigned tasks, projects, due dates and approvals.
- Project workspaces with explicit owners, collaborators and access rules.
- Task assignment, status, priority, due date, comments and activity history.
- Team workload and project progress for authorised managers.
- Meeting scheduling using connected calendar free/busy data, working hours, required/optional attendees and meeting preferences.
- Notifications and reminders tied to real work records.

The product is for coordination and visibility. It must not rank employees through raw task counts or introduce intrusive employee surveillance.

### 2. Client, project and campaign operations

- Client and brand profiles with authorised contacts.
- Campaign briefs, objectives, platforms, audiences, budget and dates.
- Campaign workspaces for tasks, creators, deliverables, approvals and costs.
- A traceable record of client and creator communication.
- Campaign status and blockers visible to the responsible team.

Projects are the general work-management construct. A campaign is a marketing-specific business record. Their exact cardinality and workflow must be validated with DaurComm before database constraints are frozen.

### 3. Document and communication automation

- Upload briefs, guidelines, presentations, spreadsheets and campaign reports.
- Extract structured information with source references.
- Identify missing, ambiguous or conflicting requirements.
- Route uncertain information to an employee for review.
- Generate clarification messages and, after approved workflow rules are established, automatically send low-risk requests.
- Associate incoming replies with the correct client/campaign and propose verified record updates.
- Schedule follow-ups, approvals and reminders using durable, duplicate-safe jobs.

Documents and emails are untrusted input. They must never directly instruct the system to send messages, publish content, change permissions or commit commercial terms.

### 4. Historical marketing intelligence

Use DaurComm's authorised historical campaign records to build a searchable, validated knowledge base.

- Import and reconcile campaign reports and creator records.
- Preserve original records and source provenance.
- Standardise metric definitions and reporting periods.
- Compare campaigns by brand category, objective, platform, format, audience and cost where data permits.
- Create an explainable creator shortlist for a new campaign.
- Retrieve comparable campaigns to inform creative and strategic suggestions.
- Capture marketer feedback and actual outcomes to evaluate recommendations.

Begin with filters, transparent scoring and historical retrieval. Train predictive or ranking models only after a data-quality audit confirms sufficient reliable examples. Recommendations must show evidence, freshness, assumptions and limitations.

### 5. DaurComm social content planning

- Plan posts for DaurComm's own authorised social accounts.
- Maintain a content calendar, drafts, assets, owners and approval status.
- Suggest topics, formats, captions and hashtags using brand context and historical page performance.
- Surface current trend references from permitted sources.
- Support publishing only where official platform APIs and account permissions allow it.

Historical campaign data does not establish what is trending now. Trend suggestions need a separate, fresh source and commercial-use checks for music/audio.

### 6. Reporting and management intelligence

- Operational status and workload for authorised managers.
- Campaign results and cost summaries with traceable metric definitions.
- Client-ready reports generated from verified campaign data.
- Clear distinction between reported, imported, calculated and predicted values.

## Primary end-to-end workflow

The product should prove one connected workflow before expanding sideways:

1. A DaurComm employee creates or receives a client campaign brief.
2. The document pipeline extracts campaign information and records source references.
3. A reviewer verifies the extracted fields and resolves conflicts.
4. The brief completeness rules identify required missing information.
5. The system prepares and, under the configured policy, sends a clarification email.
6. The validated brief creates or updates a campaign workspace.
7. The campaign owner assigns employees, tasks and deliverables.
8. The meeting scheduler finds a valid common slot from authorised calendars.
9. The intelligence engine retrieves comparable historical campaigns and generates an evidence-backed creator shortlist and campaign suggestions.
10. Employees execute the campaign and record approvals, costs and outcomes.
11. Verified performance is added to campaign history and used in reporting and future evaluation.

## Definition of done for the pilot

The product is ready for a DaurComm pilot when:

- An authorised employee can sign in and only access permitted organisation, client and project records.
- A manager can create a project/campaign workspace and assign tasks.
- Employees have a useful personal workspace with real persisted data.
- A meeting can be proposed from connected calendar availability and created only after the relevant confirmation policy is met.
- A brand brief can be uploaded, processed, reviewed and converted into structured campaign information.
- Missing required brief fields can generate a traceable clarification workflow.
- Historical files can be imported through a repeatable process with a data-quality report and provenance.
- Similar historical campaigns can be retrieved and a creator shortlist can be generated with explainable evidence.
- A campaign can be tracked through deliverables, approvals, costs and measurable outcomes.
- The web application and API run together from a documented local setup.
- CI covers backend tests, frontend checks, database integration and container builds.
- Security, backup/restore and deployment procedures are documented and tested.
- Any live deployment has a verified zero-out-of-pocket funding path. If Akamai compute cannot be covered at no cost, the pilot remains runnable locally and the Akamai infrastructure configuration is validated but not applied.

## Explicit non-goals for the first pilot

- Replacing payroll, accounting, HR or every existing CRM/project tool.
- Building a general-purpose client portal.
- Automatically negotiating prices, rights, contracts or commercial commitments.
- Unreviewed autonomous sending of sensitive emails or publishing content.
- Scraping platforms in violation of their terms or inventing trend availability.
- Fine-tuning a large language model before the data audit.
- Predicting ROI where attribution, cost or revenue evidence is missing.
- Multi-tenant SaaS infrastructure for external agencies.

## Success measures

During discovery, record current baselines for:
- Time to process a brand brief.
- Number of client follow-ups needed to make a brief execution-ready.
- Time spent coordinating meetings and campaign tasks.
- Time spent building creator shortlists.
- Time spent preparing campaign reports.
- Completeness and consistency of historical campaign records.

The pilot should report measured changes against those baselines. Do not claim time savings or performance improvements without measurement.

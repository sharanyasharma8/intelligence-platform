import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  ArrowLeft,
  CalendarDays,
  CheckCircle2,
  Clock3,
  FolderKanban,
  Megaphone,
  MessageSquareText,
  Plus,
  Send,
  ThumbsUp,
  UserRound,
  WalletCards
} from "lucide-react";
import { Link, useParams } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import { apiRequest } from "../lib/api";

type Campaign = {
  id: string; name: string; client_id: string; client_name: string; brand_id: string | null;
  brand_name: string | null; project_id: string; project_name: string; campaign_type: string;
  status: string; objective: string | null; start_date: string | null; end_date: string | null;
  budget_amount: string | null; budget_currency: string | null;
};
type Member = { user_id: string; full_name: string; email: string; role: string; is_active: boolean };
type Deliverable = {
  id: string; campaign_id: string; project_id: string; owner_id: string; owner_name: string;
  owner_email: string; created_by_id: string; title: string; description: string | null;
  deliverable_type: string; quantity: number; due_date: string | null; status: string;
  submitted_at: string | null; created_at: string; updated_at: string;
};
type Review = {
  id: string; deliverable_id: string; reviewer_id: string; reviewer_name: string;
  decision: "approved" | "changes_requested"; comment: string | null; created_at: string;
};
type CampaignCost = {
  id: string; campaign_id: string; entry_type: "charge" | "credit"; category: string;
  amount: string; currency: string; description: string | null; source_reference: string | null;
  incurred_on: string; created_by_id: string; created_by_name: string; created_at: string;
};
type FinancialSummary = {
  campaign_id: string; budget_amount: string | null; currency: string | null;
  total_charges: string; total_credits: string; net_spend: string;
  remaining_budget: string | null; entry_count: number;
};

const statuses = ["draft", "brief_pending", "ready", "active", "on_hold", "completed", "cancelled"];
const deliverableTypes = [
  ["reel", "Reel / short video"],
  ["story", "Story"],
  ["static_post", "Static post"],
  ["carousel", "Carousel"],
  ["ugc_video", "UGC video"],
  ["press_release", "Press release"],
  ["report", "Report"],
  ["other", "Other"]
];

function formatDate(value: string | null): string {
  if (!value) return "Not set";
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? value
    : new Intl.DateTimeFormat(undefined, { dateStyle: "medium" }).format(date);
}

function formatDateTime(value: string): string {
  const date = new Date(value);
  return Number.isNaN(date.getTime())
    ? value
    : new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" }).format(date);
}

function formatMoney(value: string | null, currency: string | null): string {
  if (value === null) return "Not set";
  if (!currency) return value;
  try {
    return new Intl.NumberFormat(undefined, {
      style: "currency",
      currency,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    }).format(Number(value));
  } catch {
    return `${currency} ${value}`;
  }
}

export default function CampaignDetailPage() {
  const { campaignId = "" } = useParams();
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [error, setError] = useState("");
  const [nextStatus, setNextStatus] = useState("");
  const [showCreate, setShowCreate] = useState(false);
  const [deliverableTitle, setDeliverableTitle] = useState("");
  const [deliverableDescription, setDeliverableDescription] = useState("");
  const [deliverableType, setDeliverableType] = useState("reel");
  const [deliverableQuantity, setDeliverableQuantity] = useState("1");
  const [deliverableDueDate, setDeliverableDueDate] = useState("");
  const [deliverableOwner, setDeliverableOwner] = useState("");
  const [expandedHistoryId, setExpandedHistoryId] = useState("");
  const [reviewingId, setReviewingId] = useState("");
  const [reviewComment, setReviewComment] = useState("");
  const [budgetAmount, setBudgetAmount] = useState("");
  const [budgetCurrency, setBudgetCurrency] = useState("");
  const [costType, setCostType] = useState<"charge" | "credit">("charge");
  const [costCategory, setCostCategory] = useState("production");
  const [costAmount, setCostAmount] = useState("");
  const [costCurrency, setCostCurrency] = useState("");
  const [costDescription, setCostDescription] = useState("");
  const [costReference, setCostReference] = useState("");
  const [costDate, setCostDate] = useState("");

  const campaign = useQuery({
    queryKey: ["campaign", campaignId],
    queryFn: () => apiRequest<Campaign>(`/api/v1/campaigns/${campaignId}`),
    enabled: Boolean(campaignId)
  });
  const members = useQuery({
    queryKey: ["project-members", campaign.data?.project_id],
    queryFn: () => apiRequest<Member[]>(`/api/v1/projects/${campaign.data?.project_id}/members`),
    enabled: Boolean(campaign.data?.project_id)
  });
  const deliverables = useQuery({
    queryKey: ["campaign-deliverables", campaignId],
    queryFn: () => apiRequest<Deliverable[]>(`/api/v1/campaigns/${campaignId}/deliverables`),
    enabled: Boolean(campaignId)
  });
  const reviews = useQuery({
    queryKey: ["deliverable-reviews", expandedHistoryId],
    queryFn: () => apiRequest<Review[]>(`/api/v1/deliverables/${expandedHistoryId}/reviews`),
    enabled: Boolean(expandedHistoryId)
  });
  const financialSummary = useQuery({
    queryKey: ["campaign-financial-summary", campaignId],
    queryFn: () => apiRequest<FinancialSummary>(`/api/v1/campaigns/${campaignId}/financial-summary`),
    enabled: Boolean(campaignId)
  });
  const costs = useQuery({
    queryKey: ["campaign-costs", campaignId],
    queryFn: () => apiRequest<CampaignCost[]>(`/api/v1/campaigns/${campaignId}/costs`),
    enabled: Boolean(campaignId)
  });

  useEffect(() => {
    if (campaign.data) {
      setBudgetAmount(campaign.data.budget_amount ?? "");
      setBudgetCurrency(campaign.data.budget_currency ?? "");
      setCostCurrency(campaign.data.budget_currency ?? "");
    }
  }, [campaign.data]);

  const currentMembership = (members.data ?? []).find((member) => member.user_id === user?.id);
  const canManageProject = user?.role === "admin"
    || currentMembership?.role === "owner"
    || currentMembership?.role === "editor";

  const invalidateWorkflow = async (projectId?: string) => {
    await queryClient.invalidateQueries({ queryKey: ["campaign-deliverables", campaignId] });
    await queryClient.invalidateQueries({ queryKey: ["campaigns"] });
    await queryClient.invalidateQueries({ queryKey: ["campaign-financial-summary", campaignId] });
    await queryClient.invalidateQueries({ queryKey: ["campaign-costs", campaignId] });
    await queryClient.invalidateQueries({ queryKey: ["campaign", campaignId] });
    if (projectId) {
      await queryClient.invalidateQueries({ queryKey: ["project-activity", projectId] });
    }
  };

  const updateStatus = useMutation({
    mutationFn: () => apiRequest<Campaign>(`/api/v1/campaigns/${campaignId}`, {
      method: "PATCH", body: { status: nextStatus }
    }),
    onSuccess: async () => {
      setError("");
      setNextStatus("");
      await queryClient.invalidateQueries({ queryKey: ["campaign", campaignId] });
      await invalidateWorkflow(campaign.data?.project_id);
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Campaign could not be updated.")
  });

  const updateBudget = useMutation({
    mutationFn: () => apiRequest<Campaign>(`/api/v1/campaigns/${campaignId}`, {
      method: "PATCH",
      body: {
        budget_amount: budgetAmount.trim() ? budgetAmount : null,
        budget_currency: budgetCurrency.trim() ? budgetCurrency.trim().toUpperCase() : null
      }
    }),
    onSuccess: async () => {
      setError("");
      await queryClient.invalidateQueries({ queryKey: ["campaign", campaignId] });
      await queryClient.invalidateQueries({ queryKey: ["campaign-financial-summary", campaignId] });
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Campaign budget could not be saved.")
  });

  const createCost = useMutation({
    mutationFn: () => apiRequest<CampaignCost>(`/api/v1/campaigns/${campaignId}/costs`, {
      method: "POST",
      body: {
        entry_type: costType,
        category: costCategory,
        amount: costAmount,
        currency: costCurrency.trim().toUpperCase(),
        description: costDescription || null,
        source_reference: costReference || null,
        incurred_on: costDate
      }
    }),
    onSuccess: async () => {
      setCostAmount("");
      setCostDescription("");
      setCostReference("");
      setError("");
      await invalidateWorkflow(campaign.data?.project_id);
      await queryClient.invalidateQueries({ queryKey: ["campaign", campaignId] });
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Cost entry could not be recorded.")
  });

  const createDeliverable = useMutation({
    mutationFn: () => apiRequest<Deliverable>(`/api/v1/campaigns/${campaignId}/deliverables`, {
      method: "POST",
      body: {
        title: deliverableTitle,
        description: deliverableDescription || null,
        deliverable_type: deliverableType,
        quantity: Number(deliverableQuantity),
        due_date: deliverableDueDate || null,
        owner_id: deliverableOwner
      }
    }),
    onSuccess: async () => {
      setDeliverableTitle("");
      setDeliverableDescription("");
      setDeliverableType("reel");
      setDeliverableQuantity("1");
      setDeliverableDueDate("");
      setDeliverableOwner("");
      setShowCreate(false);
      setError("");
      await invalidateWorkflow(campaign.data?.project_id);
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Deliverable could not be created.")
  });

  const startWork = useMutation({
    mutationFn: (id: string) => apiRequest<Deliverable>(`/api/v1/deliverables/${id}/start`, { method: "POST" }),
    onSuccess: async () => {
      setError("");
      await invalidateWorkflow(campaign.data?.project_id);
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Work could not be started.")
  });

  const submitWork = useMutation({
    mutationFn: (id: string) => apiRequest<Deliverable>(`/api/v1/deliverables/${id}/submit`, { method: "POST" }),
    onSuccess: async () => {
      setError("");
      await invalidateWorkflow(campaign.data?.project_id);
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Deliverable could not be submitted.")
  });

  const reviewDeliverable = useMutation({
    mutationFn: (input: { id: string; decision: "approved" | "changes_requested" }) =>
      apiRequest<Review>(`/api/v1/deliverables/${input.id}/reviews`, {
        method: "POST",
        body: { decision: input.decision, comment: reviewComment || null }
      }),
    onSuccess: async (_, input) => {
      setReviewingId("");
      setReviewComment("");
      setExpandedHistoryId(input.id);
      setError("");
      await queryClient.invalidateQueries({ queryKey: ["deliverable-reviews", input.id] });
      await invalidateWorkflow(campaign.data?.project_id);
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Review could not be recorded.")
  });

  function submitDeliverable(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    createDeliverable.mutate();
  }

  function submitBudget(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    updateBudget.mutate();
  }

  function submitCost(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    createCost.mutate();
  }

  if (campaign.isLoading) return <div className="empty-message">Loading campaign...</div>;
  if (campaign.isError || !campaign.data) return <div className="empty-message error-text">This campaign is unavailable or you do not have access.</div>;

  const item = campaign.data;
  const activeMembers = (members.data ?? []).filter((member) => member.is_active);

  return (
    <>
      <div className="back-link"><Link to="/campaigns"><ArrowLeft size={15} /> All campaigns</Link></div>
      <div className="page-title-row project-detail-heading">
        <div><div className="page-eyebrow">CAMPAIGN WORKSPACE</div><h1>{item.name}</h1><p>{item.client_name}{item.brand_name ? ` · ${item.brand_name}` : ""}</p></div>
        <span className={`campaign-status ${item.status}`}>{item.status.replace("_", " ")}</span>
      </div>

      <div className="detail-columns">
        <section className="content-panel">
          <div className="panel-heading"><div><h2><Megaphone size={17} /> Campaign brief</h2><p>Campaign context linked to its delivery workspace.</p></div></div>
          <div className="campaign-detail-grid">
            <div><span>Engagement type</span><strong>{item.campaign_type.replaceAll("_", " ")}</strong></div>
            <div><span>Client</span><strong>{item.client_name}</strong></div>
            <div><span>Brand</span><strong>{item.brand_name || "Not specified"}</strong></div>
            <div><span>Start date</span><strong>{formatDate(item.start_date)}</strong></div>
            <div><span>End date</span><strong>{formatDate(item.end_date)}</strong></div>
          </div>
          <div className="campaign-objective"><span>Objective</span><p>{item.objective || "No objective has been recorded."}</p></div>
          <div className="campaign-project-link"><FolderKanban size={16} /><span>Delivery workspace</span><Link to={`/projects/${item.project_id}`}>{item.project_name}</Link></div>
        </section>

        <aside className="content-panel">
          <div className="panel-heading"><div><h2>Campaign status</h2><p>Updates are recorded in project activity.</p></div></div>
          {canManageProject ? (
            <form className="inline-form" onSubmit={(event) => { event.preventDefault(); setError(""); updateStatus.mutate(); }}>
              <label>Lifecycle stage<select value={nextStatus || item.status} onChange={(event) => setNextStatus(event.target.value)}>{statuses.map((status) => <option key={status} value={status}>{status.replaceAll("_", " ")}</option>)}</select></label>
              <button className="primary-button" type="submit" disabled={updateStatus.isPending || (nextStatus || item.status) === item.status}>{updateStatus.isPending ? "Saving..." : "Save status"}</button>
            </form>
          ) : (
            <div className="campaign-status-note"><CalendarDays size={15} /><span>Campaign status is managed by project owners and editors.</span></div>
          )}
        </aside>
      </div>

      <section className="content-panel campaign-finance-panel">
        <div className="panel-heading">
          <div><h2><WalletCards size={17} /> Budget and campaign costs</h2><p>Track the approved budget against recorded charges and credits.</p></div>
        </div>

        {financialSummary.isLoading ? <div className="empty-message">Loading financial summary...</div> :
          financialSummary.isError ? <div className="empty-message error-text">Financial summary could not be loaded.</div> :
          <div className="campaign-finance-summary">
            <div className="finance-metric"><span>Budget</span><strong>{formatMoney(financialSummary.data?.budget_amount ?? null, financialSummary.data?.currency ?? null)}</strong></div>
            <div className="finance-metric"><span>Charges</span><strong>{formatMoney(financialSummary.data?.total_charges ?? "0.00", financialSummary.data?.currency ?? null)}</strong></div>
            <div className="finance-metric"><span>Credits</span><strong>{formatMoney(financialSummary.data?.total_credits ?? "0.00", financialSummary.data?.currency ?? null)}</strong></div>
            <div className="finance-metric"><span>Net spend</span><strong>{formatMoney(financialSummary.data?.net_spend ?? "0.00", financialSummary.data?.currency ?? null)}</strong></div>
            <div className="finance-metric"><span>Remaining budget</span><strong>{formatMoney(financialSummary.data?.remaining_budget ?? null, financialSummary.data?.currency ?? null)}</strong></div>
          </div>
        }

        {canManageProject && (
          <form className="inline-form compact-form campaign-budget-form" onSubmit={submitBudget}>
            <div className="panel-subheading"><strong>Campaign budget</strong><span>Set or revise the planned amount. Currency locks after the first cost record.</span></div>
            <div className="form-row">
              <label>Budget amount<input type="number" min="0" step="0.01" value={budgetAmount} onChange={(event) => setBudgetAmount(event.target.value)} placeholder="e.g. 150000.00" /></label>
              <label>Currency<input required={budgetAmount.trim().length > 0} minLength={3} maxLength={3} value={budgetCurrency} onChange={(event) => setBudgetCurrency(event.target.value.toUpperCase())} placeholder="e.g. INR" /></label>
            </div>
            <div className="form-actions"><button className="primary-button" type="submit" disabled={updateBudget.isPending}>{updateBudget.isPending ? "Saving..." : "Save budget"}</button></div>
          </form>
        )}

        {canManageProject && (
          <form className="inline-form compact-form campaign-cost-form" onSubmit={submitCost}>
            <div className="panel-subheading"><strong>Record a cost or credit</strong><span>Entries are retained as recorded. Use a credit to document a refund or correction.</span></div>
            <div className="form-row">
              <label>Entry type<select value={costType} onChange={(event) => setCostType(event.target.value as "charge" | "credit")}><option value="charge">Cost / charge</option><option value="credit">Credit / refund</option></select></label>
              <label>Category<input required minLength={2} maxLength={80} value={costCategory} onChange={(event) => setCostCategory(event.target.value)} placeholder="e.g. creator_fee" /></label>
            </div>
            <div className="form-row">
              <label>Amount<input required type="number" min="0.01" step="0.01" value={costAmount} onChange={(event) => setCostAmount(event.target.value)} placeholder="e.g. 12500.00" /></label>
              <label>Currency<input required minLength={3} maxLength={3} value={costCurrency} onChange={(event) => setCostCurrency(event.target.value.toUpperCase())} placeholder="e.g. INR" /></label>
            </div>
            <div className="form-row">
              <label>Incurred on<input required type="date" value={costDate} onChange={(event) => setCostDate(event.target.value)} /></label>
              <label>Invoice / source reference<input maxLength={180} value={costReference} onChange={(event) => setCostReference(event.target.value)} placeholder="Invoice number or source ID" /></label>
            </div>
            <label>Description<textarea rows={2} maxLength={2000} value={costDescription} onChange={(event) => setCostDescription(event.target.value)} placeholder="Optional explanation or cost context." /></label>
            <div className="form-actions"><button className="primary-button" type="submit" disabled={createCost.isPending}>{createCost.isPending ? "Recording..." : "Record entry"}</button></div>
          </form>
        )}

        <div className="campaign-cost-ledger">
          <div className="panel-subheading"><strong>Cost ledger</strong><span>{costs.data?.length ?? 0} recorded entries</span></div>
          {costs.isLoading ? <div className="empty-message">Loading cost entries...</div> :
            costs.isError ? <div className="empty-message error-text">Cost entries could not be loaded.</div> :
            costs.data?.length === 0 ? <div className="empty-message"><strong>No costs recorded.</strong><span>Campaign charges and credits will appear here with their source references.</span></div> :
            <div className="campaign-cost-list">
              {costs.data?.map((cost) => (
                <article className="campaign-cost-item" key={cost.id}>
                  <div className="campaign-cost-item-main">
                    <strong>{cost.category.replaceAll("_", " ")}</strong>
                    <span>{cost.entry_type === "credit" ? "Credit" : "Charge"} · {formatDate(cost.incurred_on)}</span>
                    {cost.description && <p>{cost.description}</p>}
                    {cost.source_reference && <small>Source: {cost.source_reference}</small>}
                    <small>Recorded by {cost.created_by_name}</small>
                  </div>
                  <strong className={cost.entry_type === "credit" ? "cost-credit" : "cost-charge"}>{cost.entry_type === "credit" ? "−" : "+"}{formatMoney(cost.amount, cost.currency)}</strong>
                </article>
              ))}
            </div>}
        </div>
        <div className="campaign-status-note"><WalletCards size={15} /><span>Each campaign uses one ledger currency. Costs are stored as decimal amounts, and totals are derived from charge and credit entries. No foreign-exchange conversion is applied.</span></div>
      </section>

      <section className="content-panel campaign-deliverables-panel">
        <div className="panel-heading">
          <div><h2><CheckCircle2 size={17} /> Deliverables and approvals</h2><p>Assign work, submit completed items and keep each review decision.</p></div>
          {canManageProject && <button className="primary-button" type="button" onClick={() => setShowCreate((value) => !value)}><Plus size={15} /> Add deliverable</button>}
        </div>

        {showCreate && canManageProject && (
          <form className="inline-form compact-form deliverable-create-form" onSubmit={submitDeliverable}>
            <label>Deliverable title<input required minLength={2} maxLength={220} value={deliverableTitle} onChange={(event) => setDeliverableTitle(event.target.value)} placeholder="e.g. Creator reel for approval" /></label>
            <label>Description<textarea rows={2} maxLength={5000} value={deliverableDescription} onChange={(event) => setDeliverableDescription(event.target.value)} placeholder="Include the scope or acceptance criteria." /></label>
            <div className="form-row">
              <label>Format<select value={deliverableType} onChange={(event) => setDeliverableType(event.target.value)}>{deliverableTypes.map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select></label>
              <label>Quantity<input type="number" min={1} max={1000} required value={deliverableQuantity} onChange={(event) => setDeliverableQuantity(event.target.value)} /></label>
            </div>
            <div className="form-row">
              <label>Owner<select required value={deliverableOwner} onChange={(event) => setDeliverableOwner(event.target.value)}><option value="">Assign an employee...</option>{activeMembers.map((member) => <option value={member.user_id} key={member.user_id}>{member.full_name}</option>)}</select></label>
              <label>Due date<input type="date" value={deliverableDueDate} onChange={(event) => setDeliverableDueDate(event.target.value)} /></label>
            </div>
            <div className="form-actions">
              <button className="secondary-button" type="button" onClick={() => setShowCreate(false)}>Cancel</button>
              <button className="primary-button" type="submit" disabled={createDeliverable.isPending || members.isLoading || activeMembers.length === 0}>{createDeliverable.isPending ? "Adding..." : "Create deliverable"}</button>
            </div>
          </form>
        )}

        {deliverables.isLoading ? <div className="empty-message">Loading deliverables...</div> :
          deliverables.isError ? <div className="empty-message error-text">Deliverables could not be loaded.</div> :
          deliverables.data?.length === 0 ? (
            <div className="empty-message"><CheckCircle2 size={22} /><strong>No deliverables yet.</strong><span>Add the first output for this campaign and assign its owner and due date.</span></div>
          ) : (
            <div className="deliverable-list">
              {deliverables.data?.map((deliverable) => {
                const isOwner = user?.id === deliverable.owner_id;
                const canReview = canManageProject && !isOwner && deliverable.status === "submitted";
                return (
                  <article className="deliverable-card" key={deliverable.id}>
                    <div className="deliverable-card-header">
                      <div className="deliverable-heading">
                        <span className="deliverable-type">{deliverable.deliverable_type.replaceAll("_", " ")}</span>
                        <h3>{deliverable.title}</h3>
                        {deliverable.description && <p>{deliverable.description}</p>}
                      </div>
                      <span className={`deliverable-status ${deliverable.status}`}>{deliverable.status.replaceAll("_", " ")}</span>
                    </div>
                    <div className="deliverable-meta">
                      <span><UserRound size={13} /> {deliverable.owner_name}</span>
                      <span><CalendarDays size={13} /> Due {formatDate(deliverable.due_date)}</span>
                      <span><MessageSquareText size={13} /> Qty {deliverable.quantity}</span>
                    </div>
                    <div className="deliverable-actions">
                      {isOwner && ["planned", "changes_requested"].includes(deliverable.status) && (
                        <button className="secondary-button" type="button" disabled={startWork.isPending} onClick={() => startWork.mutate(deliverable.id)}>Start / restart work</button>
                      )}
                      {isOwner && deliverable.status === "in_progress" && (
                        <button className="primary-button" type="button" disabled={submitWork.isPending} onClick={() => submitWork.mutate(deliverable.id)}><Send size={14} /> Submit for review</button>
                      )}
                      {canReview && (
                        <button className="secondary-button" type="button" onClick={() => { setReviewingId(reviewingId === deliverable.id ? "" : deliverable.id); setReviewComment(""); }}>Review submission</button>
                      )}
                      <button className="text-button deliverable-history-button" type="button" onClick={() => setExpandedHistoryId(expandedHistoryId === deliverable.id ? "" : deliverable.id)}> {expandedHistoryId === deliverable.id ? "Hide review history" : "Review history"} </button>
                    </div>
                    {reviewingId === deliverable.id && canReview && (
                      <form className="deliverable-review-form" onSubmit={(event) => { event.preventDefault(); setError(""); reviewDeliverable.mutate({ id: deliverable.id, decision: "changes_requested" }); }}>
                        <label>Review comment<textarea rows={2} maxLength={2000} value={reviewComment} onChange={(event) => setReviewComment(event.target.value)} placeholder="Explain the requested changes. Required when asking for changes." /></label>
                        <div className="form-actions">
                          <button className="secondary-button" type="button" onClick={() => { setReviewingId(""); setReviewComment(""); }}>Cancel</button>
                          <button className="secondary-button" type="button" disabled={reviewDeliverable.isPending} onClick={() => reviewDeliverable.mutate({ id: deliverable.id, decision: "approved" })}><ThumbsUp size={14} /> Approve</button>
                          <button className="primary-button" type="submit" disabled={reviewDeliverable.isPending || reviewComment.trim().length === 0}>{reviewDeliverable.isPending ? "Saving..." : "Request changes"}</button>
                        </div>
                      </form>
                    )}
                    {expandedHistoryId === deliverable.id && (
                      <div className="deliverable-review-history">
                        <strong>Approval history</strong>
                        {reviews.isLoading ? <div className="empty-message">Loading review history...</div> :
                          reviews.isError ? <div className="form-error">Review history could not be loaded.</div> :
                          reviews.data?.length === 0 ? <span className="muted-inline">No review decisions have been recorded.</span> :
                          reviews.data?.map((review) => (
                            <div className="deliverable-review-entry" key={review.id}>
                              <span className={`review-decision ${review.decision}`}>{review.decision.replaceAll("_", " ")}</span>
                              <span><b>{review.reviewer_name}</b> · {formatDateTime(review.created_at)}</span>
                              {review.comment && <p>{review.comment}</p>}
                            </div>
                          ))}
                      </div>
                    )}
                  </article>
                );
              })}
            </div>
          )}
        {error && <div className="form-error deliverable-error">{error}</div>}
        <div className="campaign-status-note"><Clock3 size={15} /><span>Only the assigned employee can submit work. Project owners and editors can review it, but cannot approve their own deliverables. Review decisions are retained in the history.</span></div>
      </section>
    </>
  );
}

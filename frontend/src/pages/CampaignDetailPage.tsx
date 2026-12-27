import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowLeft, CalendarDays, FolderKanban, Megaphone } from "lucide-react";
import { Link, useParams } from "react-router-dom";

import { apiRequest } from "../lib/api";

type Campaign = {
  id: string; name: string; client_id: string; client_name: string; brand_id: string | null;
  brand_name: string | null; project_id: string; project_name: string; campaign_type: string;
  status: string; objective: string | null; start_date: string | null; end_date: string | null;
};

const statuses = ["draft", "brief_pending", "ready", "active", "on_hold", "completed", "cancelled"];

export default function CampaignDetailPage() {
  const { campaignId = "" } = useParams();
  const queryClient = useQueryClient();
  const [error, setError] = useState("");
  const campaign = useQuery({
    queryKey: ["campaign", campaignId],
    queryFn: () => apiRequest<Campaign>(`/api/v1/campaigns/${campaignId}`),
    enabled: Boolean(campaignId)
  });
  const [nextStatus, setNextStatus] = useState("");
  const updateStatus = useMutation({
    mutationFn: () => apiRequest<Campaign>(`/api/v1/campaigns/${campaignId}`, {
      method: "PATCH", body: { status: nextStatus }
    }),
    onSuccess: async () => {
      setError("");
      await queryClient.invalidateQueries({ queryKey: ["campaign", campaignId] });
      await queryClient.invalidateQueries({ queryKey: ["campaigns"] });
      await queryClient.invalidateQueries({ queryKey: ["project-activity", campaign.data?.project_id] });
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Campaign could not be updated.")
  });

  if (campaign.isLoading) return <div className="empty-message">Loading campaign...</div>;
  if (campaign.isError || !campaign.data) return <div className="empty-message error-text">This campaign is unavailable or you do not have access.</div>;

  const item = campaign.data;
  const formatDate = (value: string | null) => value ? new Intl.DateTimeFormat(undefined, { dateStyle: "medium" }).format(new Date(value)) : "Not set";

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
          <form className="inline-form" onSubmit={(event) => { event.preventDefault(); setError(""); updateStatus.mutate(); }}>
            <label>Lifecycle stage<select value={nextStatus || item.status} onChange={(event) => setNextStatus(event.target.value)}>{statuses.map((status) => <option key={status} value={status}>{status.replaceAll("_", " ")}</option>)}</select></label>
            {error && <div className="form-error">{error}</div>}
            <button className="primary-button" type="submit" disabled={updateStatus.isPending || (nextStatus || item.status) === item.status}>{updateStatus.isPending ? "Saving..." : "Save status"}</button>
          </form>
          <div className="campaign-status-note"><CalendarDays size={15} /><span>Status changes are permission-checked against the linked project and appear in its activity timeline.</span></div>
        </aside>
      </div>
    </>
  );
}

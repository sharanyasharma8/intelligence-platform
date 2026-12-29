import { useState } from "react";
import type { FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowUpRight, Megaphone, Plus } from "lucide-react";
import { Link } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import { apiRequest } from "../lib/api";

type Client = { id: string; name: string };
type Brand = { id: string; name: string };
type Project = { id: string; name: string; status: string };
type Campaign = {
  id: string; name: string; client_id: string; client_name: string; brand_name: string | null;
  project_id: string; project_name: string; campaign_type: string; status: string;
  objective: string | null; start_date: string | null; end_date: string | null;
};

const campaignTypes = [
  ["influencer", "Influencer marketing"],
  ["ugc", "UGC and content"],
  ["pr", "Public relations"],
  ["social_media", "Social media"],
  ["lead_generation", "Lead generation"],
  ["digital_project", "Website or digital project"],
  ["other", "Other"]
];

export default function CampaignsPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [showCreate, setShowCreate] = useState(false);
  const [name, setName] = useState("");
  const [clientId, setClientId] = useState("");
  const [brandId, setBrandId] = useState("");
  const [projectId, setProjectId] = useState("");
  const [campaignType, setCampaignType] = useState("influencer");
  const [objective, setObjective] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [error, setError] = useState("");

  const campaigns = useQuery({
    queryKey: ["campaigns"],
    queryFn: () => apiRequest<Campaign[]>("/api/v1/campaigns")
  });
  const clients = useQuery({
    queryKey: ["clients"],
    queryFn: () => apiRequest<Client[]>("/api/v1/clients")
  });
  const projects = useQuery({
    queryKey: ["projects"],
    queryFn: () => apiRequest<Project[]>("/api/v1/projects")
  });
  const brands = useQuery({
    queryKey: ["client-brands", clientId],
    queryFn: () => apiRequest<Brand[]>(`/api/v1/clients/${clientId}/brands`),
    enabled: Boolean(clientId)
  });

  const createCampaign = useMutation({
    mutationFn: () => apiRequest<Campaign>("/api/v1/campaigns", {
      method: "POST",
      body: {
        name, client_id: clientId, brand_id: brandId || null, project_id: projectId,
        campaign_type: campaignType, objective: objective || null,
        start_date: startDate || null, end_date: endDate || null
      }
    }),
    onSuccess: async () => {
      setName("");
      setObjective("");
      setStartDate("");
      setEndDate("");
      setBrandId("");
      setShowCreate(false);
      setError("");
      await queryClient.invalidateQueries({ queryKey: ["campaigns"] });
      await queryClient.invalidateQueries({ queryKey: ["project-activity"] });
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Campaign could not be created.")
  });

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    createCampaign.mutate();
  }

  const canCreate = user?.role === "admin" || user?.role === "manager";

  return (
    <>
      <div className="page-title-row">
        <div><div className="page-eyebrow">DELIVERY / CAMPAIGNS</div><h1>Campaigns</h1><p>Client engagements linked to the projects and teams responsible for delivery.</p></div>
        {canCreate && <button className="primary-button" onClick={() => setShowCreate((value) => !value)}><Plus size={16} /> New campaign</button>}
      </div>

      {showCreate && (
        <section className="content-panel create-panel">
          <div className="panel-heading"><div><h2>Create a campaign</h2><p>Choose the client, optional brand and project workspace that owns delivery.</p></div></div>
          <form className="inline-form" onSubmit={submit}>
            <label>Campaign name<input required minLength={2} maxLength={180} value={name} onChange={(event) => setName(event.target.value)} placeholder="e.g. Summer creator campaign" /></label>
            <div className="form-row">
              <label>Client<select required value={clientId} onChange={(event) => { setClientId(event.target.value); setBrandId(""); }}><option value="">Select a client...</option>{clients.data?.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}</select></label>
              <label>Brand<select value={brandId} onChange={(event) => setBrandId(event.target.value)} disabled={!clientId}><option value="">No specific brand</option>{brands.data?.map((brand) => <option key={brand.id} value={brand.id}>{brand.name}</option>)}</select></label>
            </div>
            <div className="form-row">
              <label>Project workspace<select required value={projectId} onChange={(event) => setProjectId(event.target.value)}><option value="">Select a project...</option>{projects.data?.map((project) => <option key={project.id} value={project.id}>{project.name}</option>)}</select></label>
              <label>Engagement type<select value={campaignType} onChange={(event) => setCampaignType(event.target.value)}>{campaignTypes.map(([value, label]) => <option value={value} key={value}>{label}</option>)}</select></label>
            </div>
            <label>Objective<textarea rows={2} maxLength={5000} value={objective} onChange={(event) => setObjective(event.target.value)} placeholder="What is this campaign expected to achieve?" /></label>
            <div className="form-row">
              <label>Start date<input type="date" value={startDate} onChange={(event) => setStartDate(event.target.value)} /></label>
              <label>End date<input type="date" min={startDate || undefined} value={endDate} onChange={(event) => setEndDate(event.target.value)} /></label>
            </div>
            {error && <div className="form-error">{error}</div>}
            <div className="form-actions">
              <button className="secondary-button" type="button" onClick={() => setShowCreate(false)}>Cancel</button>
              <button className="primary-button" type="submit" disabled={createCampaign.isPending || clients.isLoading || projects.isLoading}>{createCampaign.isPending ? "Creating..." : "Create campaign"}</button>
            </div>
          </form>
        </section>
      )}

      <section className="campaign-grid">
        {campaigns.isLoading ? <div className="empty-message">Loading campaigns...</div> :
          campaigns.isError ? <div className="empty-message error-text">Campaigns could not be loaded.</div> :
          campaigns.data?.length === 0 ? <div className="content-panel empty-message"><Megaphone size={22} /><strong>No campaigns in your workspaces.</strong><span>Campaigns appear here when they are linked to projects you can access.</span></div> :
          campaigns.data?.map((campaign) => (
            <Link to={`/campaigns/${campaign.id}`} className="campaign-card" key={campaign.id}>
              <div className="campaign-card-top"><span className="campaign-icon"><Megaphone size={18} /></span><span className={`campaign-status ${campaign.status}`}>{campaign.status.replace("_", " ")}</span></div>
              <h2>{campaign.name}</h2>
              <p>{campaign.client_name}{campaign.brand_name ? ` · ${campaign.brand_name}` : ""}</p>
              <div className="campaign-card-meta"><span>{campaign.campaign_type.replaceAll("_", " ")}</span><span>{campaign.project_name}</span></div>
              <div className="project-card-footer">Open campaign <ArrowUpRight size={15} /></div>
            </Link>
          ))}
      </section>
    </>
  );
}

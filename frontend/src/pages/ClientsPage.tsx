import { useState } from "react";
import type { FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Building2, Plus, Tag } from "lucide-react";

import { useAuth } from "../auth/AuthContext";
import { apiRequest } from "../lib/api";

type Client = { id: string; name: string; industry: string | null; website: string | null; created_at: string };
type Brand = { id: string; client_id: string; name: string; category: string | null; website: string | null };

export default function ClientsPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [selectedId, setSelectedId] = useState("");
  const [showCreate, setShowCreate] = useState(false);
  const [clientName, setClientName] = useState("");
  const [industry, setIndustry] = useState("");
  const [website, setWebsite] = useState("");
  const [brandName, setBrandName] = useState("");
  const [brandCategory, setBrandCategory] = useState("");
  const [error, setError] = useState("");

  const clients = useQuery({
    queryKey: ["clients"],
    queryFn: () => apiRequest<Client[]>("/api/v1/clients")
  });
  const selectedClient = clients.data?.find((item) => item.id === selectedId) ?? null;
  const brands = useQuery({
    queryKey: ["client-brands", selectedId],
    queryFn: () => apiRequest<Brand[]>(`/api/v1/clients/${selectedId}/brands`),
    enabled: Boolean(selectedId)
  });

  const createClient = useMutation({
    mutationFn: () => apiRequest<Client>("/api/v1/clients", {
      method: "POST",
      body: { name: clientName, industry: industry || null, website: website || null }
    }),
    onSuccess: async (created) => {
      setClientName("");
      setIndustry("");
      setWebsite("");
      setShowCreate(false);
      setSelectedId(created.id);
      setError("");
      await queryClient.invalidateQueries({ queryKey: ["clients"] });
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Client could not be created.")
  });

  const createBrand = useMutation({
    mutationFn: () => apiRequest<Brand>(`/api/v1/clients/${selectedId}/brands`, {
      method: "POST",
      body: { name: brandName, category: brandCategory || null }
    }),
    onSuccess: async () => {
      setBrandName("");
      setBrandCategory("");
      setError("");
      await queryClient.invalidateQueries({ queryKey: ["client-brands", selectedId] });
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Brand could not be created.")
  });

  function submitClient(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    createClient.mutate();
  }

  function submitBrand(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    createBrand.mutate();
  }

  const canManage = user?.role === "admin" || user?.role === "manager";

  return (
    <>
      <div className="page-title-row">
        <div>
          <div className="page-eyebrow">ACCOUNTS / CLIENTS</div>
          <h1>Clients and brands</h1>
          <p>Keep client accounts and their brand identities connected to delivery work.</p>
        </div>
        {canManage && <button className="primary-button" onClick={() => setShowCreate((value) => !value)}><Plus size={16} /> New client</button>}
      </div>

      {showCreate && (
        <section className="content-panel create-panel">
          <div className="panel-heading"><div><h2>Create a client</h2><p>Client records are visible to managers and to employees working on linked campaigns.</p></div></div>
          <form className="inline-form" onSubmit={submitClient}>
            <div className="form-row">
              <label>Client name<input required minLength={2} maxLength={180} value={clientName} onChange={(event) => setClientName(event.target.value)} placeholder="e.g. Chaayos" /></label>
              <label>Industry<input maxLength={120} value={industry} onChange={(event) => setIndustry(event.target.value)} placeholder="e.g. Food and beverage" /></label>
            </div>
            <label>Website<input maxLength={255} value={website} onChange={(event) => setWebsite(event.target.value)} placeholder="https://example.com" /></label>
            {error && <div className="form-error">{error}</div>}
            <div className="form-actions">
              <button className="secondary-button" type="button" onClick={() => setShowCreate(false)}>Cancel</button>
              <button className="primary-button" type="submit" disabled={createClient.isPending}>{createClient.isPending ? "Creating..." : "Create client"}</button>
            </div>
          </form>
        </section>
      )}

      <div className="client-workspace">
        <section className="content-panel client-list-panel">
          <div className="panel-heading"><div><h2>Client accounts</h2><p>{clients.data?.length ?? 0} accounts in your workspace</p></div></div>
          {clients.isLoading ? <div className="empty-message">Loading clients...</div> :
            clients.isError ? <div className="empty-message error-text">Clients could not be loaded.</div> :
            clients.data?.length === 0 ? <div className="empty-message"><Building2 size={22} /><strong>No client accounts yet.</strong><span>Create the first account to start organising campaign work.</span></div> :
            <div className="client-list">
              {clients.data?.map((item) => (
                <button type="button" key={item.id} className={selectedId === item.id ? "client-list-item selected" : "client-list-item"} onClick={() => { setSelectedId(item.id); setError(""); }}>
                  <span className="client-avatar"><Building2 size={17} /></span>
                  <span className="client-list-copy"><strong>{item.name}</strong><small>{item.industry || "Industry not specified"}</small></span>
                  <span className="client-chevron">›</span>
                </button>
              ))}
            </div>}
        </section>

        <section className="content-panel brand-panel">
          {!selectedClient ? (
            <div className="empty-message"><Tag size={22} /><strong>Select a client</strong><span>Brands associated with the selected client will appear here.</span></div>
          ) : (
            <>
              <div className="panel-heading"><div><h2>{selectedClient.name}</h2><p>Brands and account identity</p></div></div>
              <div className="client-meta">
                {selectedClient.industry && <span>{selectedClient.industry}</span>}
                {selectedClient.website && <a href={selectedClient.website} target="_blank" rel="noreferrer">{selectedClient.website}</a>}
              </div>
              {canManage && (
                <form className="inline-form compact-form" onSubmit={submitBrand}>
                  <label>Add a brand<input required minLength={2} maxLength={180} value={brandName} onChange={(event) => setBrandName(event.target.value)} placeholder="Brand name" /></label>
                  <div className="form-row">
                    <label>Category<input maxLength={120} value={brandCategory} onChange={(event) => setBrandCategory(event.target.value)} placeholder="e.g. Cosmetics" /></label>
                    <button className="primary-button" type="submit" disabled={createBrand.isPending}><Plus size={15} /> Add brand</button>
                  </div>
                  {error && <div className="form-error">{error}</div>}
                </form>
              )}
              {brands.isLoading ? <div className="empty-message">Loading brands...</div> :
                brands.isError ? <div className="empty-message error-text">Brands could not be loaded.</div> :
                brands.data?.length === 0 ? <div className="empty-message"><strong>No brands added.</strong><span>Add the brands that belong to this client account.</span></div> :
                <div className="brand-list">{brands.data?.map((brand) => (
                  <div className="brand-row" key={brand.id}><span className="brand-icon"><Tag size={15} /></span><div><strong>{brand.name}</strong><small>{brand.category || "Category not specified"}</small></div></div>
                ))}</div>}
            </>
          )}
        </section>
      </div>
    </>
  );
}

import { useState } from "react";
import type { FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Building2, Mail, MessageCircle, Phone, Plus, Star, Tag, UserRound } from "lucide-react";

import { useAuth } from "../auth/AuthContext";
import { apiRequest } from "../lib/api";

type Client = { id: string; name: string; industry: string | null; website: string | null; created_at: string };
type Brand = { id: string; client_id: string; name: string; category: string | null; website: string | null };
type ClientContact = {
  id: string;
  client_id: string;
  name: string;
  job_title: string | null;
  email: string | null;
  phone: string | null;
  preferred_channel: "email" | "phone" | "whatsapp" | "no_preference";
  preferred_language: string | null;
  notes: string | null;
  is_primary: boolean;
  is_active: boolean;
};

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
  const [contactName, setContactName] = useState("");
  const [contactTitle, setContactTitle] = useState("");
  const [contactEmail, setContactEmail] = useState("");
  const [contactPhone, setContactPhone] = useState("");
  const [contactChannel, setContactChannel] = useState<ClientContact["preferred_channel"]>("no_preference");
  const [contactLanguage, setContactLanguage] = useState("");
  const [contactNotes, setContactNotes] = useState("");
  const [contactPrimary, setContactPrimary] = useState(false);
  const [showInactiveContacts, setShowInactiveContacts] = useState(false);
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
  const contacts = useQuery({
    queryKey: ["client-contacts", selectedId, showInactiveContacts],
    queryFn: () => apiRequest<ClientContact[]>(
      `/api/v1/clients/${selectedId}/contacts${showInactiveContacts ? "?include_inactive=true" : ""}`
    ),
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

  const createContact = useMutation({
    mutationFn: () => apiRequest<ClientContact>(`/api/v1/clients/${selectedId}/contacts`, {
      method: "POST",
      body: {
        name: contactName,
        job_title: contactTitle || null,
        email: contactEmail || null,
        phone: contactPhone || null,
        preferred_channel: contactChannel,
        preferred_language: contactLanguage || null,
        notes: contactNotes || null,
        is_primary: contactPrimary
      }
    }),
    onSuccess: async () => {
      setContactName("");
      setContactTitle("");
      setContactEmail("");
      setContactPhone("");
      setContactChannel("no_preference");
      setContactLanguage("");
      setContactNotes("");
      setContactPrimary(false);
      setError("");
      await queryClient.invalidateQueries({ queryKey: ["client-contacts", selectedId] });
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Contact could not be created.")
  });

  const updateContact = useMutation({
    mutationFn: (input: { id: string; changes: { is_primary?: boolean; is_active?: boolean } }) =>
      apiRequest<ClientContact>(`/api/v1/clients/contacts/${input.id}`, {
        method: "PATCH",
        body: input.changes
      }),
    onSuccess: async () => {
      setError("");
      await queryClient.invalidateQueries({ queryKey: ["client-contacts", selectedId] });
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Contact could not be updated.")
  });

  function submitContact(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    createContact.mutate();
  }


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

      <section className="content-panel client-contacts-panel">
        <div className="panel-heading">
          <div><h2><UserRound size={17} /> Client contacts</h2><p>Keep account contacts and their preferred communication channel in one place.</p></div>
          {canManage && (
            <label className="contact-inactive-toggle">
              <input type="checkbox" checked={showInactiveContacts} onChange={(event) => setShowInactiveContacts(event.target.checked)} />
              Show inactive
            </label>
          )}
        </div>

        {selectedClient && canManage && (
          <form className="inline-form compact-form client-contact-form" onSubmit={submitContact}>
            <div className="panel-subheading"><strong>Add a contact</strong><span>Preferences help the team choose a suitable channel. They do not authorise messages to be sent.</span></div>
            <div className="form-row">
              <label>Contact name<input required minLength={2} maxLength={180} value={contactName} onChange={(event) => setContactName(event.target.value)} placeholder="Full name" /></label>
              <label>Job title<input maxLength={120} value={contactTitle} onChange={(event) => setContactTitle(event.target.value)} placeholder="e.g. Brand Manager" /></label>
            </div>
            <div className="form-row">
              <label>Email<input type="email" maxLength={254} value={contactEmail} onChange={(event) => setContactEmail(event.target.value)} placeholder="name@example.com" /></label>
              <label>Phone<input type="tel" maxLength={40} value={contactPhone} onChange={(event) => setContactPhone(event.target.value)} placeholder="+91 ..." /></label>
            </div>
            <div className="form-row">
              <label>Preferred channel<select value={contactChannel} onChange={(event) => setContactChannel(event.target.value as ClientContact["preferred_channel"])}>
                <option value="no_preference">No preference recorded</option>
                <option value="email">Email</option>
                <option value="phone">Phone call</option>
                <option value="whatsapp">WhatsApp</option>
              </select></label>
              <label>Preferred language<input maxLength={80} value={contactLanguage} onChange={(event) => setContactLanguage(event.target.value)} placeholder="e.g. English" /></label>
            </div>
            <label>Internal notes<textarea rows={2} maxLength={2000} value={contactNotes} onChange={(event) => setContactNotes(event.target.value)} placeholder="Optional context for the account team." /></label>
            <label className="contact-checkbox"><input type="checkbox" checked={contactPrimary} onChange={(event) => setContactPrimary(event.target.checked)} /> Set as primary contact</label>
            {error && <div className="form-error">{error}</div>}
            <div className="form-actions"><button className="primary-button" type="submit" disabled={createContact.isPending}>{createContact.isPending ? "Saving..." : "Add contact"}</button></div>
          </form>
        )}

        {!selectedClient ? (
          <div className="empty-message"><UserRound size={22} /><strong>Select a client</strong><span>Contacts for the selected client will appear here.</span></div>
        ) : contacts.isLoading ? (
          <div className="empty-message">Loading contacts...</div>
        ) : contacts.isError ? (
          <div className="empty-message error-text">Client contacts could not be loaded.</div>
        ) : contacts.data?.length === 0 ? (
          <div className="empty-message"><UserRound size={22} /><strong>No contacts recorded.</strong><span>Add an account contact and record their preferred channel when known.</span></div>
        ) : (
          <div className="client-contact-list">
            {contacts.data?.map((contact) => (
              <article className="client-contact-row" key={contact.id}>
                <div className="client-contact-copy">
                  <div className="client-contact-name">
                    <strong>{contact.name}</strong>
                    {contact.is_primary && <span><Star size={11} /> Primary</span>}
                    {!contact.is_active && <span className="inactive-contact-label">Inactive</span>}
                  </div>
                  {contact.job_title && <small>{contact.job_title}</small>}
                  <div className="client-contact-details">
                    {contact.email && <span><Mail size={12} /> {contact.email}</span>}
                    {contact.phone && <span><Phone size={12} /> {contact.phone}</span>}
                  </div>
                  <small><MessageCircle size={11} /> {contact.preferred_channel.replaceAll("_", " ")}{contact.preferred_language ? ` · ${contact.preferred_language}` : ""}</small>
                  {contact.notes && <p>{contact.notes}</p>}
                </div>
                {canManage && (
                  <div className="client-contact-actions">
                    {contact.is_active && !contact.is_primary && <button className="text-button" type="button" disabled={updateContact.isPending} onClick={() => updateContact.mutate({ id: contact.id, changes: { is_primary: true } })}>Make primary</button>}
                    <button className="text-button" type="button" disabled={updateContact.isPending} onClick={() => updateContact.mutate({ id: contact.id, changes: { is_active: !contact.is_active } })}>{contact.is_active ? "Deactivate" : "Reactivate"}</button>
                  </div>
                )}
              </article>
            ))}
          </div>
        )}
        {error && !canManage && <div className="form-error">{error}</div>}
      </section>
    </>
  );
}

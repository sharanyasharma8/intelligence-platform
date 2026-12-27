import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import {
  Activity,
  ArrowUpRight,
  Bell,
  BriefcaseBusiness,
  CalendarDays,
  CheckCircle2,
  ChevronDown,
  CircleHelp,
  FileText,
  FolderKanban,
  LayoutDashboard,
  Menu,
  Settings2,
  ShieldCheck,
  Sparkles,
  Users,
  Workflow,
  X
} from "lucide-react";

type PageId =
  | "overview"
  | "my-work"
  | "projects"
  | "campaigns"
  | "intelligence"
  | "content"
  | "documents"
  | "team"
  | "settings";

type PageCopy = {
  title: string;
  description: string;
  emptyTitle: string;
  emptyBody: string;
};

const navigation = [
  {
    label: "WORKSPACE",
    items: [
      { id: "overview" as PageId, label: "Overview", icon: LayoutDashboard },
      { id: "my-work" as PageId, label: "My work", icon: CheckCircle2 },
      { id: "projects" as PageId, label: "Projects", icon: FolderKanban },
      { id: "campaigns" as PageId, label: "Campaigns", icon: BriefcaseBusiness }
    ]
  },
  {
    label: "INTELLIGENCE",
    items: [
      { id: "intelligence" as PageId, label: "Marketing intelligence", icon: Activity },
      { id: "content" as PageId, label: "Content calendar", icon: CalendarDays },
      { id: "documents" as PageId, label: "Documents", icon: FileText }
    ]
  },
  {
    label: "ORGANISATION",
    items: [
      { id: "team" as PageId, label: "Team & access", icon: Users },
      { id: "settings" as PageId, label: "Settings", icon: Settings2 }
    ]
  }
];

const pageCopy: Record<PageId, PageCopy> = {
  overview: {
    title: "A clearer way to work.",
    description: "One workspace for the people, projects and campaigns that move DaurComm forward.",
    emptyTitle: "Your workspace is ready",
    emptyBody: "Connect the organisation's work data to see assigned tasks, active projects and campaign activity here."
  },
  "my-work": {
    title: "My work",
    description: "Tasks, ownership, deadlines and approvals assigned to you.",
    emptyTitle: "No work items connected yet",
    emptyBody: "Assigned tasks and project responsibilities will appear here when the work-management module is connected."
  },
  projects: {
    title: "Projects",
    description: "A shared view of project ownership, collaborators and delivery.",
    emptyTitle: "Projects will appear here",
    emptyBody: "Project records and membership controls have not been connected yet."
  },
  campaigns: {
    title: "Campaigns",
    description: "Manage client briefs, campaign delivery and measurable outcomes.",
    emptyTitle: "No campaign records yet",
    emptyBody: "Campaigns will appear here after client and campaign workflows are implemented."
  },
  intelligence: {
    title: "Marketing intelligence",
    description: "Turn historical campaign information into evidence-backed decisions.",
    emptyTitle: "Intelligence starts with trusted data",
    emptyBody: "Historical campaign imports, creator records and metric definitions need to be established before recommendations appear."
  },
  content: {
    title: "Content calendar",
    description: "Plan DaurComm's own social content and coordinate publishing.",
    emptyTitle: "Your content calendar is clear",
    emptyBody: "Connect the relevant social accounts and create approved content records to start planning."
  },
  documents: {
    title: "Document intelligence",
    description: "Bring briefs, reports and brand information into one searchable workspace.",
    emptyTitle: "No documents have been added",
    emptyBody: "Document upload, extraction, verification and source tracking are part of the next implementation slice."
  },
  team: {
    title: "Team & access",
    description: "Understand team structure and manage authorised project access.",
    emptyTitle: "Organisation setup is required",
    emptyBody: "Employee profiles, roles and project memberships will be managed here."
  },
  settings: {
    title: "Settings",
    description: "Configure the organisation, integrations and workspace preferences.",
    emptyTitle: "Configuration will appear here",
    emptyBody: "Organisation settings and external integrations have not been configured."
  }
};

async function fetchApiHealth(): Promise<{ status: string; service: string }> {
  const response = await fetch("/api/v1/health/ready");
  if (!response.ok) {
    throw new Error("API readiness check failed");
  }
  return response.json() as Promise<{ status: string; service: string }>;
}

function App() {
  const [activePage, setActivePage] = useState<PageId>("overview");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const page = pageCopy[activePage];

  const apiHealth = useQuery({
    queryKey: ["api-health"],
    queryFn: fetchApiHealth,
    refetchInterval: 30_000
  });

  const selectPage = (id: PageId) => {
    setActivePage(id);
    setSidebarOpen(false);
  };

  const activeLabel = navigation
    .flatMap((group) => group.items)
    .find((item) => item.id === activePage)?.label;

  return (
    <div className="app-shell">
      {sidebarOpen && (
        <button
          className="sidebar-scrim"
          aria-label="Close navigation"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <aside className={"sidebar" + (sidebarOpen ? " sidebar-open" : "")}>
        <div className="brand-lockup">
          <div className="brand-mark">D</div>
          <div>
            <div className="brand-name">daurcomm</div>
            <div className="brand-product">INTELLIGENCE PLATFORM</div>
          </div>
          <button
            className="icon-button sidebar-close"
            aria-label="Close navigation"
            onClick={() => setSidebarOpen(false)}
          >
            <X size={17} />
          </button>
        </div>

        <div className="workspace-switcher">
          <div className="workspace-avatar">D</div>
          <div className="workspace-copy">
            <strong>DaurComm</strong>
            <span>Organisation workspace</span>
          </div>
          <ChevronDown size={15} className="muted-icon" />
        </div>

        <nav className="primary-nav" aria-label="Main navigation">
          {navigation.map((group) => (
            <div className="nav-group" key={group.label}>
              <div className="nav-label">{group.label}</div>
              {group.items.map(({ id, label, icon: Icon }) => (
                <button
                  key={id}
                  className={"nav-item" + (activePage === id ? " nav-item-active" : "")}
                  onClick={() => selectPage(id)}
                  aria-current={activePage === id ? "page" : undefined}
                >
                  <Icon size={17} strokeWidth={1.8} />
                  <span>{label}</span>
                  {id === "intelligence" && <span className="nav-beta">PLANNED</span>}
                </button>
              ))}
            </div>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="security-note">
            <div className="security-icon"><ShieldCheck size={16} /></div>
            <div>
              <strong>Access-aware by design</strong>
              <span>Project information will be restricted to authorised members.</span>
            </div>
          </div>
          <div className="profile-row">
            <div className="profile-avatar">D</div>
            <div className="profile-copy">
              <strong>Local preview</strong>
              <span>No account connected</span>
            </div>
            <CircleHelp size={17} className="muted-icon" />
          </div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="icon-button mobile-menu"
              aria-label="Open navigation"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu size={20} />
            </button>
            <div className="breadcrumb">
              <span>Workspace</span>
              <span className="breadcrumb-separator">/</span>
              <strong>{activeLabel}</strong>
            </div>
          </div>
          <div className="topbar-actions">
            <div className={"connection-status " + (apiHealth.isSuccess ? "connected" : "disconnected")}>
              <span className="status-dot" />
              {apiHealth.isSuccess ? "API and database ready" : apiHealth.isLoading ? "Connecting" : "API not ready"}
            </div>
            <div className="topbar-divider" />
            <div className="topbar-icon" title="Notifications will be enabled with the workflow module">
              <Bell size={18} />
            </div>
            <div className="top-avatar">D</div>
          </div>
        </header>

        <div className="page-content">
          <section className="page-heading">
            <div>
              <div className="eyebrow"><Sparkles size={13} /> DAURCOMM WORKSPACE</div>
              <h1>{page.title}</h1>
              <p>{page.description}</p>
            </div>
            <div className="heading-context">
              <span className="context-dot" />
              Initial setup
            </div>
          </section>

          {activePage === "overview" ? (
            <>
              <section className="welcome-panel">
                <div className="welcome-copy">
                  <div className="welcome-kicker">Connected work, clearer decisions</div>
                  <h2>One workspace.<br /><span>Everything connected.</span></h2>
                  <p>Bring people, projects, campaigns and marketing intelligence into one dependable place.</p>
                  <div className="welcome-actions">
                    <button className="primary-button" onClick={() => selectPage("projects")}>
                      Explore workspace <ArrowUpRight size={16} />
                    </button>
                    <span className="setup-caption"><Workflow size={14} /> Foundation build</span>
                  </div>
                </div>
                <div className="welcome-art" aria-hidden="true">
                  <div className="art-orbit orbit-one" />
                  <div className="art-orbit orbit-two" />
                  <div className="art-core"><span>D</span></div>
                  <div className="art-node node-one"><Users size={17} /></div>
                  <div className="art-node node-two"><BriefcaseBusiness size={17} /></div>
                  <div className="art-node node-three"><Activity size={17} /></div>
                  <div className="art-node node-four"><FileText size={17} /></div>
                </div>
              </section>

              <section className="section-heading">
                <div>
                  <h2>Your workspace</h2>
                  <p>Live information will appear as modules are connected.</p>
                </div>
                <span className="section-note">NO SAMPLE BUSINESS DATA</span>
              </section>

              <section className="overview-grid">
                {[
                  { label: "My work", detail: "Tasks and approvals", icon: CheckCircle2, page: "my-work" as PageId },
                  { label: "Projects", detail: "Ownership and delivery", icon: FolderKanban, page: "projects" as PageId },
                  { label: "Campaigns", detail: "Clients and performance", icon: BriefcaseBusiness, page: "campaigns" as PageId },
                  { label: "Intelligence", detail: "Evidence-backed insights", icon: Activity, page: "intelligence" as PageId }
                ].map(({ label, detail, icon: Icon, page: target }) => (
                  <button className="overview-card" key={label} onClick={() => selectPage(target)}>
                    <div className="overview-card-icon"><Icon size={19} /></div>
                    <div className="overview-card-copy">
                      <strong>{label}</strong>
                      <span>{detail}</span>
                    </div>
                    <ArrowUpRight size={16} className="card-arrow" />
                  </button>
                ))}
              </section>

              <section className="setup-panel">
                <div className="setup-icon"><CheckCircle2 size={19} /></div>
                <div className="setup-content">
                  <h3>Application foundation</h3>
                  <p>The web shell and API health check are connected. Business records, employee access, integrations and intelligence workflows will be introduced in tested implementation stages.</p>
                  <div className="setup-tags">
                    <span><span className="mini-dot success-dot" /> Web application</span>
                    <span><span className={"mini-dot " + (apiHealth.isSuccess ? "success-dot" : "pending-dot")} /> API service</span>
                    <span><span className="mini-dot pending-dot" /> Business modules</span>
                  </div>
                </div>
              </section>
            </>
          ) : (
            <section className="empty-state-panel">
              <div className="empty-state-icon">
                {activePage === "intelligence" ? <Sparkles size={25} /> :
                  activePage === "documents" ? <FileText size={25} /> :
                    activePage === "content" ? <CalendarDays size={25} /> :
                      <Workflow size={25} />}
              </div>
              <div className="empty-state-eyebrow">MODULE NOT CONNECTED</div>
              <h2>{page.emptyTitle}</h2>
              <p>{page.emptyBody}</p>
              <div className="empty-state-footnote">
                <ShieldCheck size={15} />
                <span>No fabricated company information is displayed.</span>
              </div>
            </section>
          )}

          <footer className="page-footer">
            <span>DAURCOMM INTELLIGENCE PLATFORM</span>
            <span>Foundation build · 0.1.0</span>
          </footer>
        </div>
      </main>
    </div>
  );
}

export default App;

import {
  Activity,
  Building2,
  Megaphone,
  CalendarDays,
  CheckSquare,
  FolderKanban,
  LayoutDashboard,
  LogOut,
  Settings2,
  Users
} from "lucide-react";
import { NavLink, Outlet } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import PasswordChangePage from "../pages/PasswordChangePage";

const groups = [
  {
    title: "WORKSPACE",
    links: [
      { to: "/", label: "Overview", icon: LayoutDashboard, end: true },
      { to: "/my-work", label: "My work", icon: CheckSquare },
      { to: "/projects", label: "Projects", icon: FolderKanban },
      { to: "/clients", label: "Clients and brands", icon: Building2 },
      { to: "/campaigns", label: "Campaigns", icon: Megaphone }
    ]
  },
  {
    title: "ORGANISATION",
    links: [
      { to: "/team", label: "Team & access", icon: Users },
      { to: "/intelligence", label: "Marketing intelligence", icon: Activity },
      { to: "/calendar", label: "Calendar", icon: CalendarDays },
      { to: "/settings", label: "Settings", icon: Settings2 }
    ]
  }
];

export default function AppLayout() {
  const { user, signOut } = useAuth();

  if (user?.password_change_required) return <PasswordChangePage />;

  return (
    <div className="workspace-shell">
      <aside className="workspace-sidebar">
        <div className="workspace-brand">
          <div className="brand-mark">D</div>
          <div>
            <div className="brand-name">daurcomm</div>
            <div className="brand-product">INTELLIGENCE PLATFORM</div>
          </div>
        </div>

        <div className="workspace-identity">
          <div className="workspace-avatar">D</div>
          <div className="workspace-identity-copy">
            <strong>DaurComm</strong>
            <span>Organisation workspace</span>
          </div>
        </div>

        <nav className="workspace-nav" aria-label="Main navigation">
          {groups.map((group) => (
            <div className="workspace-nav-group" key={group.title}>
              <div className="workspace-nav-title">{group.title}</div>
              {group.links.map(({ to, label, icon: Icon, end }) => (
                <NavLink
                  key={to}
                  to={to}
                  end={end}
                  className={({ isActive }) => isActive ? "workspace-nav-link active" : "workspace-nav-link"}
                >
                  <Icon size={17} strokeWidth={1.8} />
                  <span>{label}</span>
                </NavLink>
              ))}
            </div>
          ))}
        </nav>

        <div className="workspace-sidebar-bottom">
          <div className="workspace-user">
            <div className="workspace-user-avatar">{user?.full_name.slice(0, 1).toUpperCase()}</div>
            <div className="workspace-user-copy">
              <strong>{user?.full_name}</strong>
              <span>{user?.role}</span>
            </div>
            <button className="signout-button" onClick={signOut} aria-label="Sign out" title="Sign out">
              <LogOut size={16} />
            </button>
          </div>
        </div>
      </aside>

      <main className="workspace-main">
        <header className="workspace-topbar">
          <div className="workspace-breadcrumb">DaurComm <span>/</span> Workspace</div>
          <div className="workspace-topbar-status">
            <span className="ready-dot" /> Signed in
          </div>
        </header>
        <div className="workspace-page">
          <Outlet />
        </div>
      </main>
    </div>
  );
}

import { useQuery } from "@tanstack/react-query";
import { ArrowUpRight, CheckCircle2, Clock3, FolderKanban } from "lucide-react";
import { Link } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import { apiRequest } from "../lib/api";

type MyTask = {
  id: string;
  project_id: string;
  project_name: string;
  title: string;
  description: string | null;
  status: "todo" | "in_progress" | "blocked" | "done";
  priority: "low" | "normal" | "high" | "urgent";
  due_at: string | null;
  created_by_id: string;
};

export default function DashboardPage() {
  const { user } = useAuth();
  const tasks = useQuery({
    queryKey: ["my-work"],
    queryFn: () => apiRequest<MyTask[]>("/api/v1/my-work/tasks")
  });
  const projects = useQuery({
    queryKey: ["projects"],
    queryFn: () => apiRequest<Array<{ id: string; name: string; status: string }>>("/api/v1/projects")
  });

  const openTasks = (tasks.data ?? []).filter((task) => task.status !== "done");
  const inProgress = openTasks.filter((task) => task.status === "in_progress").length;
  const blocked = openTasks.filter((task) => task.status === "blocked").length;

  return (
    <>
      <div className="page-title-row">
        <div>
          <div className="page-eyebrow">YOUR WORKSPACE</div>
          <h1>Good day, {user?.full_name.split(" ")[0]}.</h1>
          <p>Here is what is happening across the work assigned to you.</p>
        </div>
      </div>

      <section className="metric-grid">
        <div className="metric-card">
          <div className="metric-icon green"><CheckCircle2 size={19} /></div>
          <span>Open tasks</span>
          <strong>{tasks.isLoading ? "—" : openTasks.length}</strong>
          <small>Assigned to you</small>
        </div>
        <div className="metric-card">
          <div className="metric-icon blue"><Clock3 size={19} /></div>
          <span>In progress</span>
          <strong>{tasks.isLoading ? "—" : inProgress}</strong>
          <small>Currently being worked on</small>
        </div>
        <div className="metric-card">
          <div className="metric-icon amber"><FolderKanban size={19} /></div>
          <span>Projects</span>
          <strong>{projects.isLoading ? "—" : projects.data?.length ?? 0}</strong>
          <small>Projects you can access</small>
        </div>
      </section>

      {blocked > 0 && <div className="inline-notice">{blocked} task{blocked === 1 ? "" : "s"} currently marked as blocked.</div>}

      <section className="content-panel">
        <div className="panel-heading">
          <div>
            <h2>Your assigned work</h2>
            <p>Only tasks assigned to your account are shown here.</p>
          </div>
          <Link to="/my-work" className="subtle-link">View all <ArrowUpRight size={14} /></Link>
        </div>
        {tasks.isLoading ? (
          <div className="empty-message">Loading your work...</div>
        ) : tasks.isError ? (
          <div className="empty-message error-text">Your work could not be loaded. Refresh and try again.</div>
        ) : openTasks.length === 0 ? (
          <div className="empty-message">
            <div className="empty-illustration"><CheckCircle2 size={22} /></div>
            <strong>You are all caught up.</strong>
            <span>New tasks assigned to you will appear here.</span>
          </div>
        ) : (
          <div className="task-list">
            {openTasks.slice(0, 8).map((task) => (
              <Link to={`/projects/${task.project_id}`} className="task-row" key={task.id}>
                <div className={`task-status-dot ${task.status}`} />
                <div className="task-row-main">
                  <strong>{task.title}</strong>
                  <span>{task.project_name}</span>
                </div>
                <span className={`priority-pill ${task.priority}`}>{task.priority}</span>
                <span className="task-row-status">{task.status.replace("_", " ")}</span>
                <ArrowUpRight size={15} className="muted-arrow" />
              </Link>
            ))}
          </div>
        )}
      </section>
    </>
  );
}

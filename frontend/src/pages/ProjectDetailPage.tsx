import { useState } from "react";
import type { FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowLeft, Clock3, Plus, Users } from "lucide-react";
import { Link, useParams } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import { apiRequest } from "../lib/api";

type Project = { id: string; name: string; description: string | null; status: string; owner_id: string };
type Employee = { id: string; full_name: string; email: string; role: string; is_active: boolean };
type Member = { user_id: string; full_name: string; email: string; role: string; is_active: boolean };
type Task = { id: string; title: string; description: string | null; status: string; priority: string; due_at: string | null };
type Activity = {
  id: string;
  event_type: string;
  summary: string;
  actor_name: string | null;
  details: Record<string, unknown>;
  created_at: string;
};

function formatActivityTime(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" }).format(date);
}

export default function ProjectDetailPage() {
  const { projectId = "" } = useParams();
  const { user } = useAuth();
  const client = useQueryClient();
  const [taskTitle, setTaskTitle] = useState("");
  const [taskDescription, setTaskDescription] = useState("");
  const [taskPriority, setTaskPriority] = useState("normal");
  const [assigneeIds, setAssigneeIds] = useState<string[]>([]);
  const [memberId, setMemberId] = useState("");
  const [error, setError] = useState("");

  const project = useQuery({
    queryKey: ["project", projectId],
    queryFn: () => apiRequest<Project>(`/api/v1/projects/${projectId}`),
    enabled: Boolean(projectId)
  });
  const members = useQuery({
    queryKey: ["project-members", projectId],
    queryFn: () => apiRequest<Member[]>(`/api/v1/projects/${projectId}/members`),
    enabled: Boolean(projectId)
  });
  const tasks = useQuery({
    queryKey: ["project-tasks", projectId],
    queryFn: () => apiRequest<Task[]>(`/api/v1/projects/${projectId}/tasks`),
    enabled: Boolean(projectId)
  });
  const activity = useQuery({
    queryKey: ["project-activity", projectId],
    queryFn: () => apiRequest<Activity[]>(`/api/v1/projects/${projectId}/activity?limit=30`),
    enabled: Boolean(projectId)
  });
  const employees = useQuery({
    queryKey: ["employees"],
    queryFn: () => apiRequest<Employee[]>("/api/v1/organization/users"),
    enabled: user?.role === "admin" || user?.role === "manager"
  });

  const currentMembership = (members.data ?? []).find((member) => member.user_id === user?.id);
  const canManage = user?.role === "admin" || currentMembership?.role === "owner" || currentMembership?.role === "editor";
  const knownMemberIds = new Set((members.data ?? []).map((member) => member.user_id));
  const availableEmployees = (employees.data ?? []).filter((employee) => employee.is_active && !knownMemberIds.has(employee.id));

  const addMember = useMutation({
    mutationFn: () => apiRequest<Member>(`/api/v1/projects/${projectId}/members`, {
      method: "POST", body: { user_id: memberId, role: "member" }
    }),
    onSuccess: async () => {
      setMemberId("");
      setError("");
      await client.invalidateQueries({ queryKey: ["project-members", projectId] });
      await client.invalidateQueries({ queryKey: ["project-activity", projectId] });
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Could not add this employee.")
  });

  const createTask = useMutation({
    mutationFn: () => apiRequest<Task>(`/api/v1/projects/${projectId}/tasks`, {
      method: "POST",
      body: { title: taskTitle, description: taskDescription || null, priority: taskPriority, assignee_ids: assigneeIds }
    }),
    onSuccess: async () => {
      setTaskTitle("");
      setTaskDescription("");
      setAssigneeIds([]);
      setError("");
      await client.invalidateQueries({ queryKey: ["project-tasks", projectId] });
      await client.invalidateQueries({ queryKey: ["project-activity", projectId] });
      await client.invalidateQueries({ queryKey: ["my-work"] });
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Could not create this task.")
  });

  function submitTask(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    createTask.mutate();
  }

  if (project.isLoading) return <div className="empty-message">Loading project...</div>;
  if (project.isError || !project.data) return <div className="empty-message error-text">This project is unavailable or you do not have access.</div>;

  return (
    <>
      <div className="back-link"><Link to="/projects"><ArrowLeft size={15} /> All projects</Link></div>
      <div className="page-title-row project-detail-heading">
        <div><div className="page-eyebrow">PROJECT WORKSPACE</div><h1>{project.data.name}</h1><p>{project.data.description || "Work, ownership and delivery for this project."}</p></div>
        <span className={`project-status ${project.data.status}`}>{project.data.status.replace("_", " ")}</span>
      </div>

      <div className="detail-columns">
        <section className="content-panel detail-main-panel">
          <div className="panel-heading"><div><h2>Tasks and deliverables</h2><p>Work assigned to project members.</p></div></div>
          {canManage && (
            <form className="inline-form compact-form" onSubmit={submitTask}>
              <label>Task title<input required minLength={2} maxLength={220} value={taskTitle} onChange={(event) => setTaskTitle(event.target.value)} placeholder="What needs to be done?" /></label>
              <label>Description<textarea rows={2} value={taskDescription} onChange={(event) => setTaskDescription(event.target.value)} placeholder="Add useful context..." /></label>
              <div className="form-row">
                <label>Priority<select value={taskPriority} onChange={(event) => setTaskPriority(event.target.value)}><option value="low">Low</option><option value="normal">Normal</option><option value="high">High</option><option value="urgent">Urgent</option></select></label>
                <label>Assign to<select multiple size={Math.min(Math.max((members.data ?? []).length, 2), 5)} value={assigneeIds} onChange={(event) => setAssigneeIds(Array.from(event.target.selectedOptions, (option) => option.value))} aria-label="Assign task to employees">{(members.data ?? []).filter((member) => member.is_active).map((member) => <option key={member.user_id} value={member.user_id}>{member.full_name}</option>)}</select><small>Select one or more project members. Leave blank for an unassigned task.</small></label>
                <button className="primary-button" type="submit" disabled={createTask.isPending}><Plus size={15} /> Add task</button>
              </div>
              {error && <div className="form-error">{error}</div>}
            </form>
          )}
          {tasks.isLoading ? <div className="empty-message">Loading tasks...</div> :
            tasks.isError ? <div className="empty-message error-text">Tasks could not be loaded.</div> :
            tasks.data?.length === 0 ? <div className="empty-message"><strong>No tasks yet.</strong><span>Project tasks will appear here as work is assigned.</span></div> :
            <div className="task-list">
              {tasks.data?.map((task) => (
                <div className="task-row" key={task.id}>
                  <div className={`task-status-dot ${task.status}`} />
                  <div className="task-row-main"><strong>{task.title}</strong><span>{task.description || "No description"} · {task.status.replace("_", " ")}</span></div>
                  <span className={`priority-pill ${task.priority}`}>{task.priority}</span>
                </div>
              ))}
            </div>}
        </section>

        <aside className="content-panel detail-side-panel">
          <div className="panel-heading"><div><h2><Users size={17} /> Project members</h2><p>People with access to this workspace.</p></div></div>
          {canManage && availableEmployees.length > 0 && (
            <form className="member-add-form" onSubmit={(event) => { event.preventDefault(); addMember.mutate(); }}>
              <select required value={memberId} onChange={(event) => setMemberId(event.target.value)} aria-label="Select employee to add">
                <option value="">Add an employee...</option>
                {availableEmployees.map((employee) => <option value={employee.id} key={employee.id}>{employee.full_name}</option>)}
              </select>
              <button className="icon-action-button" type="submit" disabled={addMember.isPending} aria-label="Add project member"><Plus size={17} /></button>
            </form>
          )}
          <div className="member-list">
            {(members.data ?? []).map((member) => (
              <div className="member-item" key={member.user_id}>
                <div className="member-avatar">{member.full_name.slice(0, 1).toUpperCase()}</div>
                <div className="member-copy"><strong>{member.full_name}</strong><span>{member.email}</span></div>
                <span className="member-role">{member.role}{member.is_active ? "" : " · Inactive"}</span>
              </div>
            ))}
            {members.data?.length === 0 && <div className="empty-message">No members yet.</div>}
          </div>
        </aside>
      </div>

      <section className="content-panel activity-panel">
        <div className="panel-heading">
          <div><h2><Clock3 size={17} /> Recent activity</h2><p>Project and task changes visible to this workspace.</p></div>
        </div>
        {activity.isLoading ? <div className="empty-message">Loading activity...</div> :
          activity.isError ? <div className="empty-message error-text">Project activity could not be loaded.</div> :
          activity.data?.length === 0 ? (
            <div className="empty-message"><strong>No activity yet.</strong><span>Project updates, member changes and task progress will appear here.</span></div>
          ) : (
            <div className="activity-feed">
              {activity.data?.map((event) => {
                const resourceLabel = typeof event.details.resource_label === "string"
                  ? ` · ${event.details.resource_label}`
                  : "";
                return (
                <article className="activity-item" key={event.id}>
                  <span className="activity-marker" aria-hidden="true" />
                  <div className="activity-copy">
                    <div><strong>{event.actor_name ?? "System"}</strong><span>{event.summary}{resourceLabel}</span></div>
                    <time dateTime={event.created_at}>{formatActivityTime(event.created_at)}</time>
                  </div>
                </article>
                );
              })}
            </div>
          )}
      </section>
    </>
  );
}

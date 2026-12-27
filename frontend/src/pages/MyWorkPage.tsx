import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckCircle2 } from "lucide-react";
import { apiRequest } from "../lib/api";

type Task = {
  id: string;
  project_id: string;
  project_name: string;
  title: string;
  description: string | null;
  status: "todo" | "in_progress" | "blocked" | "done";
  priority: "low" | "normal" | "high" | "urgent";
  due_at: string | null;
};

export default function MyWorkPage() {
  const client = useQueryClient();
  const tasks = useQuery({
    queryKey: ["my-work"],
    queryFn: () => apiRequest<Task[]>("/api/v1/my-work/tasks")
  });
  const updateStatus = useMutation({
    mutationFn: ({ id, status }: { id: string; status: Task["status"] }) =>
      apiRequest<Task>(`/api/v1/tasks/${id}`, { method: "PATCH", body: { status } }),
    onSuccess: async () => {
      await client.invalidateQueries({ queryKey: ["my-work"] });
      await client.invalidateQueries({ queryKey: ["projects"] });
      await client.invalidateQueries({ queryKey: ["project-activity"] });
    }
  });

  const ordered = [...(tasks.data ?? [])].sort((a, b) => {
    const order = { blocked: 0, in_progress: 1, todo: 2, done: 3 };
    return order[a.status] - order[b.status];
  });

  return (
    <>
      <div className="page-title-row">
        <div><div className="page-eyebrow">WORKSPACE / MY WORK</div><h1>My work</h1><p>Tasks assigned to you across the projects you can access.</p></div>
      </div>
      <section className="content-panel">
        <div className="panel-heading"><div><h2>Task list</h2><p>Update the status as work progresses.</p></div></div>
        {tasks.isLoading ? <div className="empty-message">Loading tasks...</div> :
          tasks.isError ? <div className="empty-message error-text">Tasks could not be loaded.</div> :
          ordered.length === 0 ? (
            <div className="empty-message"><div className="empty-illustration"><CheckCircle2 size={22} /></div><strong>No tasks assigned to you.</strong><span>Tasks assigned by a project owner or editor will show up here.</span></div>
          ) : (
            <div className="task-list">
              {ordered.map((task) => (
                <div className="task-row task-row-editable" key={task.id}>
                  <div className={`task-status-dot ${task.status}`} />
                  <div className="task-row-main"><strong>{task.title}</strong><span>{task.project_name}</span></div>
                  <span className={`priority-pill ${task.priority}`}>{task.priority}</span>
                  <select aria-label={`Status for ${task.title}`} value={task.status} disabled={updateStatus.isPending} onChange={(event) => updateStatus.mutate({ id: task.id, status: event.target.value as Task["status"] })}>
                    <option value="todo">To do</option>
                    <option value="in_progress">In progress</option>
                    <option value="blocked">Blocked</option>
                    <option value="done">Done</option>
                  </select>
                </div>
              ))}
            </div>
          )}
      </section>
    </>
  );
}

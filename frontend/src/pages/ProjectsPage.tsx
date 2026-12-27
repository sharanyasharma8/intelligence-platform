import { useState } from "react";
import type { FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { ArrowUpRight, FolderKanban, Plus } from "lucide-react";
import { Link } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";
import { ApiError, apiRequest } from "../lib/api";

type Project = {
  id: string;
  name: string;
  description: string | null;
  status: "active" | "on_hold" | "completed" | "archived";
  owner_id: string;
  created_at: string;
};

export default function ProjectsPage() {
  const { user } = useAuth();
  const client = useQueryClient();
  const [showCreate, setShowCreate] = useState(false);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [error, setError] = useState("");

  const projects = useQuery({
    queryKey: ["projects"],
    queryFn: () => apiRequest<Project[]>("/api/v1/projects")
  });

  const createProject = useMutation({
    mutationFn: () => apiRequest<Project>("/api/v1/projects", {
      method: "POST",
      body: { name, description: description || null }
    }),
    onSuccess: async () => {
      await client.invalidateQueries({ queryKey: ["projects"] });
      setName("");
      setDescription("");
      setShowCreate(false);
      setError("");
    },
    onError: (cause) => setError(cause instanceof ApiError ? cause.message : "Project could not be created.")
  });

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    createProject.mutate();
  }

  const canCreate = user?.role === "admin" || user?.role === "manager";

  return (
    <>
      <div className="page-title-row">
        <div>
          <div className="page-eyebrow">WORKSPACE / PROJECTS</div>
          <h1>Projects</h1>
          <p>Workspaces shared with the people responsible for delivery.</p>
        </div>
        {canCreate && (
          <button className="primary-button" onClick={() => setShowCreate((value) => !value)}>
            <Plus size={16} /> New project
          </button>
        )}
      </div>

      {showCreate && (
        <section className="content-panel create-panel">
          <div className="panel-heading">
            <div><h2>Create a project</h2><p>You will become its owner.</p></div>
          </div>
          <form className="inline-form" onSubmit={submit}>
            <label>Project name<input required minLength={2} maxLength={180} value={name} onChange={(event) => setName(event.target.value)} placeholder="e.g. Client launch campaign" /></label>
            <label>Description<textarea maxLength={5000} rows={3} value={description} onChange={(event) => setDescription(event.target.value)} placeholder="What is this project responsible for?" /></label>
            {error && <div className="form-error">{error}</div>}
            <div className="form-actions">
              <button className="secondary-button" type="button" onClick={() => setShowCreate(false)}>Cancel</button>
              <button className="primary-button" disabled={createProject.isPending} type="submit">{createProject.isPending ? "Creating..." : "Create project"}</button>
            </div>
          </form>
        </section>
      )}

      <section className="project-grid">
        {projects.isLoading ? <div className="empty-message">Loading projects...</div> :
          projects.isError ? <div className="empty-message error-text">Projects could not be loaded.</div> :
          projects.data?.length === 0 ? (
            <div className="content-panel empty-message">
              <div className="empty-illustration"><FolderKanban size={22} /></div>
              <strong>No projects shared with you yet.</strong>
              <span>When you are added to a project, it will appear here.</span>
            </div>
          ) : projects.data?.map((project) => (
            <Link to={`/projects/${project.id}`} className="project-card" key={project.id}>
              <div className="project-card-top">
                <div className="project-card-icon"><FolderKanban size={19} /></div>
                <span className={`project-status ${project.status}`}>{project.status.replace("_", " ")}</span>
              </div>
              <h2>{project.name}</h2>
              <p>{project.description || "No project description has been added."}</p>
              <div className="project-card-footer">Open workspace <ArrowUpRight size={15} /></div>
            </Link>
          ))}
      </section>
    </>
  );
}

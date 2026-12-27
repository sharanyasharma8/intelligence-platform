import { useState } from "react";
import type { FormEvent } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Plus, Users } from "lucide-react";

import { useAuth } from "../auth/AuthContext";
import { apiRequest } from "../lib/api";

type Employee = { id: string; email: string; full_name: string; role: "admin" | "manager" | "employee"; is_active: boolean };

export default function TeamPage() {
  const { user } = useAuth();
  const client = useQueryClient();
  const [email, setEmail] = useState("");
  const [fullName, setFullName] = useState("");
  const [role, setRole] = useState<Employee["role"]>("employee");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const employees = useQuery({
    queryKey: ["employees"],
    queryFn: () => apiRequest<Employee[]>("/api/v1/organization/users"),
    enabled: user?.role === "admin" || user?.role === "manager"
  });

  const updateStatus = useMutation({
    mutationFn: (employee: Employee) => apiRequest<Employee>(`/api/v1/organization/users/${employee.id}/status`, {
      method: "PATCH",
      body: { is_active: !employee.is_active }
    }),
    onSuccess: async () => {
      setError("");
      await client.invalidateQueries({ queryKey: ["employees"] });
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Employee status could not be be changed.")
  });

  const createEmployee = useMutation({
    mutationFn: () => apiRequest<Employee>("/api/v1/organization/users", {
      method: "POST",
      body: { email, full_name: fullName, role, temporary_password: password }
    }),
    onSuccess: async () => {
      setEmail("");
      setFullName("");
      setRole("employee");
      setPassword("");
      setError("");
      await client.invalidateQueries({ queryKey: ["employees"] });
    },
    onError: (cause) => setError(cause instanceof Error ? cause.message : "Employee could not be added.")
  });

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    createEmployee.mutate();
  }

  if (user?.role !== "admin" && user?.role !== "manager") {
    return <div className="empty-message error-text">You do not have permission to view the employee directory.</div>;
  }

  return (
    <>
      <div className="page-title-row"><div><div className="page-eyebrow">ORGANISATION / TEAM</div><h1>Team & access</h1><p>Employee accounts and organisation roles.</p></div></div>
      {user.role === "admin" && (
        <section className="content-panel">
          <div className="panel-heading"><div><h2>Add an employee</h2><p>New accounts receive a temporary password to change through the agreed account process.</p></div></div>
          <form className="inline-form team-create-form" onSubmit={submit}>
            <div className="form-row">
              <label>Full name<input required minLength={2} maxLength={160} value={fullName} onChange={(event) => setFullName(event.target.value)} /></label>
              <label>Work email<input required type="email" value={email} onChange={(event) => setEmail(event.target.value)} /></label>
            </div>
            <div className="form-row">
              <label>Organisation role<select value={role} onChange={(event) => setRole(event.target.value as Employee["role"])}><option value="employee">Employee</option><option value="manager">Manager</option><option value="admin">Administrator</option></select></label>
              <label>Temporary password<input required type="password" minLength={12} maxLength={128} value={password} onChange={(event) => setPassword(event.target.value)} /></label>
            </div>
            {error && <div className="form-error">{error}</div>}
            <div className="form-actions"><button className="primary-button" type="submit" disabled={createEmployee.isPending}><Plus size={15} /> {createEmployee.isPending ? "Adding..." : "Add employee"}</button></div>
          </form>
        </section>
      )}
      {error && <div className="form-error" role="alert">{error}</div>}
      <section className="content-panel">
        <div className="panel-heading"><div><h2><Users size={17} /> Employee directory</h2><p>Only managers and administrators can view this list. Inactive accounts cannot sign in.</p></div></div>
        {employees.isLoading ? <div className="empty-message">Loading team...</div> :
          employees.isError ? <div className="empty-message error-text">The employee directory could not be loaded.</div> :
          <div className="member-list">
            {employees.data?.map((employee) => (
              <div className="member-item" key={employee.id}>
                <div className="member-avatar">{employee.full_name.slice(0, 1).toUpperCase()}</div>
                <div className="member-copy"><strong>{employee.full_name}</strong><span>{employee.email}</span></div>
                <span className="member-role">{employee.role} · {employee.is_active ? "Active" : "Inactive"}</span>
                {user.role === "admin" && employee.id !== user.id && (
                  <button
                    className="text-button"
                    type="button"
                    disabled={updateStatus.isPending}
                    onClick={() => updateStatus.mutate(employee)}
                  >
                    {employee.is_active ? "Deactivate" : "Reactivate"}
                  </button>
                )}
              </div>
            ))}
            {employees.data?.length === 0 && <div className="empty-message">No employees found.</div>}
          </div>}
      </section>
    </>
  );
}

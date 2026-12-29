import { useState } from "react";
import type { FormEvent } from "react";
import { KeyRound, ShieldCheck } from "lucide-react";

import { useAuth } from "../auth/AuthContext";
import { apiRequest } from "../lib/api";

export default function PasswordChangePage() {
  const { user, refreshUser, signOut } = useAuth();
  const [currentPassword, setCurrentPassword] = useState("");
  const [newPassword, setNewPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    if (newPassword.length < 12) {
      setError("Use at least 12 characters for your new password.");
      return;
    }
    if (newPassword !== confirmation) {
      setError("The new passwords do not match.");
      return;
    }

    setSaving(true);
    try {
      await apiRequest("/api/v1/auth/change-password", {
        method: "POST",
        body: { current_password: currentPassword, new_password: newPassword }
      });
      await refreshUser();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Your password could not be updated.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <main className="login-shell">
      <section className="login-card">
        <div className="login-logo"><div className="brand-mark"><KeyRound size={20} /></div></div>
        <div className="login-eyebrow">ACCOUNT SECURITY</div>
        <h1>Set your password.</h1>
        <p className="login-description">Your account was created by an administrator. Choose a private password before opening your workspace.</p>
        <form className="login-form" onSubmit={submit}>
          <label htmlFor="current-password">Temporary password</label>
          <input id="current-password" type="password" autoComplete="current-password" required value={currentPassword} onChange={(event) => setCurrentPassword(event.target.value)} />
          <label htmlFor="new-password">New password</label>
          <input id="new-password" type="password" autoComplete="new-password" minLength={12} maxLength={128} required value={newPassword} onChange={(event) => setNewPassword(event.target.value)} />
          <label htmlFor="confirm-password">Confirm new password</label>
          <input id="confirm-password" type="password" autoComplete="new-password" minLength={12} maxLength={128} required value={confirmation} onChange={(event) => setConfirmation(event.target.value)} />
          {error && <div className="form-error" role="alert">{error}</div>}
          <button className="primary-button login-submit" type="submit" disabled={saving}>{saving ? "Updating..." : "Update password"}</button>
        </form>
        <div className="login-security"><ShieldCheck size={16} /> Signed in as {user?.email}. You can sign out if this is not your account.</div>
        <button className="text-button" type="button" onClick={signOut}>Sign out</button>
      </section>
      <div className="login-footer">DAURCOMM INTELLIGENCE PLATFORM · ACCOUNT SECURITY</div>
    </main>
  );
}

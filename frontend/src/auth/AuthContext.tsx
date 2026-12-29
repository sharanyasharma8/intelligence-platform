import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import type { ReactNode } from "react";

import { apiRequest } from "../lib/api";

export type UserRole = "admin" | "manager" | "employee";

export type AuthUser = {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  password_change_required: boolean;
  created_at: string;
};

type AuthContextValue = {
  user: AuthUser | null;
  loading: boolean;
  signIn: (email: string, password: string) => Promise<void>;
  signOut: () => void;
  refreshUser: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);

  const signOut = useCallback(() => {
    sessionStorage.removeItem("daurcomm_access_token");
    setUser(null);
  }, []);

  const refreshUser = useCallback(async () => {
    const currentUser = await apiRequest<AuthUser>("/api/v1/auth/me");
    setUser(currentUser);
  }, []);

  useEffect(() => {
    let active = true;
    const token = sessionStorage.getItem("daurcomm_access_token");
    if (!token) {
      setLoading(false);
      return;
    }

    apiRequest<AuthUser>("/api/v1/auth/me")
      .then((currentUser) => {
        if (active) setUser(currentUser);
      })
      .catch(() => {
        if (active) signOut();
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    const handleUnauthorized = () => signOut();
    window.addEventListener("daurcomm:unauthorized", handleUnauthorized);
    return () => {
      active = false;
      window.removeEventListener("daurcomm:unauthorized", handleUnauthorized);
    };
  }, [signOut]);

  const signIn = useCallback(async (email: string, password: string) => {
    const result = await apiRequest<{ access_token: string }>("/api/v1/auth/login", {
      method: "POST",
      body: { email, password }
    });
    sessionStorage.setItem("daurcomm_access_token", result.access_token);
    await refreshUser();
  }, [refreshUser]);

  const value = useMemo(
    () => ({ user, loading, signIn, signOut, refreshUser }),
    [user, loading, signIn, signOut, refreshUser]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const value = useContext(AuthContext);
  if (!value) throw new Error("useAuth must be used within AuthProvider.");
  return value;
}

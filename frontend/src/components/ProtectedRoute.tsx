import { Navigate, Outlet, useLocation } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";

export default function ProtectedRoute() {
  const { user, loading } = useAuth();
  const location = useLocation();

  if (loading) {
    return <div className="app-loading">Loading your workspace...</div>;
  }

  if (!user) {
    return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  }

  if (user.password_change_required && location.pathname !== "/change-password") {
    return <Navigate to="/change-password" replace />;
  }

  if (!user.password_change_required && location.pathname === "/change-password") {
    return <Navigate to="/" replace />;
  }

  return <Outlet />;
}

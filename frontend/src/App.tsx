import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import AppLayout from "./components/AppLayout";
import ProtectedRoute from "./components/ProtectedRoute";
import DashboardPage from "./pages/DashboardPage";
import CampaignDetailPage from "./pages/CampaignDetailPage";
import CampaignsPage from "./pages/CampaignsPage";
import ClientsPage from "./pages/ClientsPage";
import LoginPage from "./pages/LoginPage";
import PasswordChangePage from "./pages/PasswordChangePage";
import MyWorkPage from "./pages/MyWorkPage";
import ProjectDetailPage from "./pages/ProjectDetailPage";
import ProjectsPage from "./pages/ProjectsPage";
import TeamPage from "./pages/TeamPage";

function ComingSoonPage({ title }: { title: string }) {
  return (
    <>
      <div className="page-title-row">
        <div><div className="page-eyebrow">DAURCOMM WORKSPACE</div><h1>{title}</h1><p>This module will be connected in a later delivery milestone.</p></div>
      </div>
      <section className="content-panel empty-message">
        <strong>This module is not connected yet.</strong>
        <span>No sample company data is shown. The feature will be introduced when its workflow and data requirements are ready.</span>
      </section>
    </>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route element={<ProtectedRoute />}>
          <Route path="/change-password" element={<PasswordChangePage />} />
          <Route element={<AppLayout />}>
            <Route index element={<DashboardPage />} />
            <Route path="/my-work" element={<MyWorkPage />} />
            <Route path="/projects" element={<ProjectsPage />} />
            <Route path="/projects/:projectId" element={<ProjectDetailPage />} />
            <Route path="/clients" element={<ClientsPage />} />
            <Route path="/campaigns" element={<CampaignsPage />} />
            <Route path="/campaigns/:campaignId" element={<CampaignDetailPage />} />
            <Route path="/team" element={<TeamPage />} />
            <Route path="/intelligence" element={<ComingSoonPage title="Marketing intelligence" />} />
            <Route path="/calendar" element={<ComingSoonPage title="Calendar" />} />
            <Route path="/settings" element={<ComingSoonPage title="Settings" />} />
          </Route>
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  );
}

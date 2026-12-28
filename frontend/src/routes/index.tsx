import React from "react";
import { Navigate, Route, Routes } from "react-router-dom";

import { PublicLayout } from "../layouts/PublicLayout";
import { AuthLayout } from "../layouts/AuthLayout";
import { AppLayout } from "../layouts/AppLayout";
import { AnalysisLayout } from "../layouts/AnalysisLayout";
import { AdminLayout } from "../layouts/AdminLayout";
import { ProtectedRoute } from "./ProtectedRoute";
import { AdminRoute } from "./AdminRoute";

import { LandingPage } from "../pages/public/LandingPage";
import { DemoPage } from "../pages/public/DemoPage";
import { MethodologyPage } from "../pages/public/MethodologyPage";
import { LimitationsPage } from "../pages/public/LimitationsPage";
import { ModelCardsPage } from "../pages/public/ModelCardsPage";
import { ContactPage } from "../pages/public/ContactPage";
import { PrivacyPage } from "../pages/public/PrivacyPage";
import { TermsPage } from "../pages/public/TermsPage";

import { LoginPage } from "../pages/auth/LoginPage";
import { RegisterPage } from "../pages/auth/RegisterPage";
import { VerifyEmailPage } from "../pages/auth/VerifyEmailPage";
import { ForgotPasswordPage } from "../pages/auth/ForgotPasswordPage";
import { ResetPasswordPage } from "../pages/auth/ResetPasswordPage";

import { DashboardPage } from "../pages/app/DashboardPage";
import { UploadPage } from "../pages/app/UploadPage";
import { BatchUploadPage } from "../pages/app/BatchUploadPage";
import { AnalysesListPage } from "../pages/app/AnalysesListPage";
import { ComparePage } from "../pages/app/ComparePage";
import { ReportsArchivePage } from "../pages/app/ReportsArchivePage";
import { ApiKeysPage } from "../pages/app/ApiKeysPage";

import { AnalysisOverviewPage } from "../pages/app/analysis/AnalysisOverviewPage";
import { VisualForensicsPage } from "../pages/app/analysis/VisualForensicsPage";
import { FacesAnalysisPage } from "../pages/app/analysis/FacesAnalysisPage";
import { VideoTimelinePage } from "../pages/app/analysis/VideoTimelinePage";
import { MetadataPage } from "../pages/app/analysis/MetadataPage";
import { ModelBreakdownPage } from "../pages/app/analysis/ModelBreakdownPage";
import { ForensicReportPage } from "../pages/app/analysis/ForensicReportPage";

import { ProfileSettingsPage } from "../pages/app/settings/ProfileSettingsPage";
import { SecuritySettingsPage } from "../pages/app/settings/SecuritySettingsPage";
import { RetentionSettingsPage } from "../pages/app/settings/RetentionSettingsPage";
import { NotificationSettingsPage } from "../pages/app/settings/NotificationSettingsPage";

import { SharedReportPage } from "../pages/shared/SharedReportPage";

import { AdminOverviewPage } from "../pages/admin/AdminOverviewPage";
import { AdminModelsPage } from "../pages/admin/AdminModelsPage";
import { AdminJobsPage } from "../pages/admin/AdminJobsPage";
import { AdminAuditLogsPage } from "../pages/admin/AdminAuditLogsPage";
import { AdminUsersPage } from "../pages/admin/AdminUsersPage";

import { ForbiddenPage } from "../pages/errors/ForbiddenPage";
import { NotFoundPage } from "../pages/errors/NotFoundPage";
import { ServerErrorPage } from "../pages/errors/ServerErrorPage";

export const AppRoutes: React.FC = () => (
  <Routes>
    {/* Public & Transparency */}
    <Route element={<PublicLayout />}>
      <Route path="/" element={<LandingPage />} />
      <Route path="/demo" element={<DemoPage />} />
      <Route path="/methodology" element={<MethodologyPage />} />
      <Route path="/limitations" element={<LimitationsPage />} />
      <Route path="/model-cards" element={<ModelCardsPage />} />
      <Route path="/contact" element={<ContactPage />} />
      <Route path="/privacy" element={<PrivacyPage />} />
      <Route path="/terms" element={<TermsPage />} />
    </Route>

    {/* Auth */}
    <Route path="/auth" element={<AuthLayout />}>
      <Route path="login" element={<LoginPage />} />
      <Route path="register" element={<RegisterPage />} />
      <Route path="verify-email" element={<VerifyEmailPage />} />
      <Route path="forgot-password" element={<ForgotPasswordPage />} />
      <Route path="reset-password" element={<ResetPasswordPage />} />
    </Route>

    {/* Core Workspace */}
    <Route
      path="/app"
      element={
        <ProtectedRoute>
          <AppLayout />
        </ProtectedRoute>
      }
    >
      <Route index element={<Navigate to="/app/dashboard" replace />} />
      <Route path="dashboard" element={<DashboardPage />} />
      <Route path="upload" element={<UploadPage />} />
      <Route path="batch" element={<BatchUploadPage />} />
      <Route path="analyses" element={<AnalysesListPage />} />
      <Route path="analyses/:analysisId" element={<AnalysisLayout />}>
        <Route index element={<Navigate to="overview" replace />} />
        <Route path="overview" element={<AnalysisOverviewPage />} />
        <Route path="visual-forensics" element={<VisualForensicsPage />} />
        <Route path="faces" element={<FacesAnalysisPage />} />
        <Route path="timeline" element={<VideoTimelinePage />} />
        <Route path="metadata" element={<MetadataPage />} />
        <Route path="models" element={<ModelBreakdownPage />} />
        <Route path="report" element={<ForensicReportPage />} />
      </Route>
      <Route path="compare" element={<ComparePage />} />
      <Route path="reports" element={<ReportsArchivePage />} />
      <Route path="api-keys" element={<ApiKeysPage />} />
      <Route path="settings" element={<Navigate to="/app/settings/profile" replace />} />
      <Route path="settings/profile" element={<ProfileSettingsPage />} />
      <Route path="settings/security" element={<SecuritySettingsPage />} />
      <Route path="settings/data-retention" element={<RetentionSettingsPage />} />
      <Route path="settings/notifications" element={<NotificationSettingsPage />} />
    </Route>

    {/* Shared Read-Only Report */}
    <Route path="/shared/reports/:shareToken" element={<SharedReportPage />} />

    {/* Admin / Model Ops */}
    <Route
      path="/admin"
      element={
        <AdminRoute>
          <AppLayout />
        </AdminRoute>
      }
    >
      <Route element={<AdminLayout />}>
        <Route index element={<Navigate to="/admin/overview" replace />} />
        <Route path="overview" element={<AdminOverviewPage />} />
        <Route path="models" element={<AdminModelsPage />} />
        <Route path="jobs" element={<AdminJobsPage />} />
        <Route path="audit-logs" element={<AdminAuditLogsPage />} />
        <Route path="users" element={<AdminUsersPage />} />
      </Route>
    </Route>

    {/* Errors */}
    <Route path="/403" element={<ForbiddenPage />} />
    <Route path="/500" element={<ServerErrorPage />} />
    <Route path="/404" element={<NotFoundPage />} />
    <Route path="*" element={<NotFoundPage />} />
  </Routes>
);

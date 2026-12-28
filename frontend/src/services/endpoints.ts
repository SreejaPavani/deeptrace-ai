export const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api/v1";

export function wsBaseUrl(): string {
  if (import.meta.env.VITE_WS_BASE_URL) return import.meta.env.VITE_WS_BASE_URL;
  const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
  return `${proto}//${window.location.host}/api/v1`;
}

export const ENDPOINTS = {
  health: "/health",
  capabilities: "/system/capabilities",
  modelsInfo: "/models/info",
  authLogin: "/auth/login",
  authRegister: "/auth/register",
  authLogout: "/auth/logout",
  authMe: "/auth/me",
  forgotPassword: "/auth/forgot-password",
  resetPassword: "/auth/reset-password",
  mediaUpload: "/media/upload",
  analyses: "/analyses",
  reports: "/reports",
  sharedReport: (token: string) => `/shared/reports/${token}`,
  apiKeys: "/api-keys",
  webhooks: "/webhooks",
  usersMe: "/users/me",
  usersRetention: "/users/me/retention",
  adminMetrics: "/admin/metrics",
  adminJobs: "/admin/jobs",
  adminModels: "/admin/models",
  adminAuditLogs: "/admin/audit-logs",
  adminUsers: "/admin/users",
};

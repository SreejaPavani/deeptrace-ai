export interface User {
  id: string;
  email: string;
  full_name: string;
  organization: string;
  role: "analyst" | "admin";
  is_verified: boolean;
  mfa_enabled: boolean;
  retention_days: number;
  notify_on_complete: boolean;
  notify_on_webhook_fail: boolean;
  is_active?: boolean;
}

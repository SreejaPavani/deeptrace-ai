# Route Map

See [architecture.md](./architecture.md) for how each route maps to backend services.

## Frontend Routes
- Public: `/`, `/demo`, `/methodology`, `/limitations`, `/model-cards`, `/contact`, `/privacy`, `/terms`
- Auth: `/auth/login`, `/auth/register`, `/auth/verify-email`, `/auth/forgot-password`, `/auth/reset-password`
- Workspace: `/app/dashboard`, `/app/upload`, `/app/batch`, `/app/analyses`, `/app/compare`, `/app/reports`, `/app/api-keys`
- Analysis Tabs: `/app/analyses/:analysisId/{overview,visual-forensics,faces,timeline,metadata,models,report}`
- Settings: `/app/settings/{profile,security,data-retention,notifications}`
- Shared: `/shared/reports/:shareToken`
- Admin: `/admin/{overview,models,jobs,audit-logs,users}`
- Errors: `/403`, `/404`, `/500`

## Backend API Routes (`/api/v1`)
- Health: `GET /health`, `GET /ready`, `GET /api/v1/system/capabilities`
- Auth: `register`, `login`, `refresh`, `logout`, `me`, `forgot-password`, `reset-password`
- Media: `upload`, `upload/init`, `:mediaId/complete`, `:mediaId`, `:mediaId/stream`, `:mediaId/thumbnail`, `DELETE :mediaId`
- Analyses: `POST /`, `POST /batch`, `GET /`, `GET /:id`, `GET /:id/status`, `WS /:id/events`, `POST /:id/reanalyze`, `DELETE /:id`
- Evidence: `visual-forensics`, `regions`, `faces`, `timeline`, `metadata`, `models`, `compare`, `feedback`
- Reports: `POST /analyses/:id/reports`, `GET /reports`, `GET /reports/:id`, `GET /reports/:id/download`, `POST /reports/:id/share`, `DELETE /reports/:id/share/:shareId`, `GET /shared/reports/:shareToken`
- Transparency: `GET /models/info`
- User & Integrations: `users/me`, `users/me/retention`, `api-keys`, `webhooks`
- Admin: `metrics`, `jobs`, `jobs/:id/retry`, `models`, `audit-logs`, `users`

export interface ShareLinkItem {
  id: string;
  token: string;
  share_url: string;
  expires_at: string;
  is_revoked: boolean;
}

export interface ForensicReportItem {
  id: string;
  analysis_id: string;
  title: string;
  summary: Record<string, unknown>;
  pdf_url: string;
  json_url: string;
  share_links: ShareLinkItem[];
  created_at: string | null;
}

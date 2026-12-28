import React, { useEffect, useState } from "react";
import { Trash2 } from "lucide-react";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";

interface ApiKeyItem { id: string; name: string; key_prefix: string; created_at: string; }
interface WebhookItem { id: string; url: string; events: string[]; }

export const ApiKeysPage: React.FC = () => {
  const [keys, setKeys] = useState<ApiKeyItem[]>([]);
  const [hooks, setHooks] = useState<WebhookItem[]>([]);
  const [keyName, setKeyName] = useState("");
  const [newSecret, setNewSecret] = useState<string | null>(null);
  const [hookUrl, setHookUrl] = useState("");

  const load = async () => {
    const [k, w] = await Promise.all([
      apiRequest<{ items: ApiKeyItem[] }>(ENDPOINTS.apiKeys),
      apiRequest<{ items: WebhookItem[] }>(ENDPOINTS.webhooks),
    ]);
    setKeys(k.items);
    setHooks(w.items);
  };

  useEffect(() => { void load(); }, []);

  const addKey = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiRequest<{ secret_key: string }>(ENDPOINTS.apiKeys, {
      method: "POST",
      body: JSON.stringify({ name: keyName }),
    });
    setNewSecret(res.secret_key);
    setKeyName("");
    await load();
  };

  const addHook = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiRequest(ENDPOINTS.webhooks, {
      method: "POST",
      body: JSON.stringify({ url: hookUrl, events: ["analysis.completed"] }),
    });
    setHookUrl("");
    await load();
  };

  return (
    <div className="stack">
      <div>
        <h1 className="page-title">API Keys &amp; Webhooks</h1>
        <p className="page-subtitle">Automate DeepTrace AI media screening via `X-API-Key` headers and completion callbacks.</p>
      </div>
      <div className="grid-2">
        <div className="card stack">
          <h3 className="section-title" style={{ margin: 0 }}>API Keys</h3>
          {newSecret && (
            <div className="alert-success">
              Copy this secret now (shown once): <code className="mono">{newSecret}</code>
            </div>
          )}
          <form className="row" onSubmit={addKey}>
            <input className="input" required placeholder="Key label (e.g., Moderation Bot)" value={keyName} onChange={(e) => setKeyName(e.target.value)} />
            <button type="submit" className="btn btn-primary btn-sm">Create</button>
          </form>
          {keys.map((k) => (
            <div key={k.id} className="row-between card-elevated" style={{ padding: "10px 12px" }}>
              <div>
                <div style={{ fontWeight: 600, fontSize: "0.88rem" }}>{k.name}</div>
                <div className="mono" style={{ fontSize: "0.75rem", color: "var(--text-muted)" }}>{k.key_prefix}••••••</div>
              </div>
              <button type="button" className="btn btn-danger btn-sm" onClick={async () => { await apiRequest(`${ENDPOINTS.apiKeys}/${k.id}`, { method: "DELETE" }); await load(); }}>
                <Trash2 size={13} />
              </button>
            </div>
          ))}
        </div>

        <div className="card stack">
          <h3 className="section-title" style={{ margin: 0 }}>Webhooks</h3>
          <form className="row" onSubmit={addHook}>
            <input className="input" type="url" required placeholder="https://example.com/webhooks/deeptrace" value={hookUrl} onChange={(e) => setHookUrl(e.target.value)} />
            <button type="submit" className="btn btn-primary btn-sm">Add</button>
          </form>
          {hooks.map((w) => (
            <div key={w.id} className="row-between card-elevated" style={{ padding: "10px 12px" }}>
              <div className="mono" style={{ fontSize: "0.78rem", wordBreak: "break-all" }}>{w.url}</div>
              <button type="button" className="btn btn-danger btn-sm" onClick={async () => { await apiRequest(`${ENDPOINTS.webhooks}/${w.id}`, { method: "DELETE" }); await load(); }}>
                <Trash2 size={13} />
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

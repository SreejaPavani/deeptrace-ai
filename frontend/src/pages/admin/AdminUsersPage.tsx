import React, { useEffect, useState } from "react";
import { apiRequest } from "../../services/apiClient";
import { ENDPOINTS } from "../../services/endpoints";
import type { User } from "../../types/user";

export const AdminUsersPage: React.FC = () => {
  const [users, setUsers] = useState<User[]>([]);
  const load = () => apiRequest<{ items: User[] }>(ENDPOINTS.adminUsers).then((r) => setUsers(r.items));
  useEffect(() => { void load(); }, []);

  return (
    <div className="card table-wrap">
      <table className="dt-table">
        <thead><tr><th>Name</th><th>Email</th><th>Organization</th><th>Role</th><th>Retention</th></tr></thead>
        <tbody>
          {users.map((u) => (
            <tr key={u.id}>
              <td style={{ fontWeight: 600 }}>{u.full_name}</td>
              <td className="mono" style={{ fontSize: "0.82rem" }}>{u.email}</td>
              <td>{u.organization}</td>
              <td><span className={u.role === "admin" ? "badge badge-cyan" : "badge badge-slate"}>{u.role}</span></td>
              <td className="mono">{u.retention_days}d</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};

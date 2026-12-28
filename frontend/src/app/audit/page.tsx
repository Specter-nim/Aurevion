"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useSession } from "@/context/SessionContext";
import { ApiError, api } from "@/lib/api";
import type { AuditLogItem } from "@/lib/types";

export default function AuditPage() {
  const { session } = useSession();
  const [items, setItems] = useState<AuditLogItem[]>([]);
  const [total, setTotal] = useState(0);
  const [actorId, setActorId] = useState("");
  const [action, setAction] = useState("");
  const [entityId, setEntityId] = useState("");
  const [offset, setOffset] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const limit = 25;

  const loadAudit = useCallback(async () => {
    setError(null);
    try {
      const res = await api.listAuditLogs(session, {
        actor_id: actorId || undefined,
        action: action || undefined,
        entity_id: entityId || undefined,
        limit,
        offset,
      });
      setItems(res.items);
      setTotal(res.total);
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error cargando auditoría");
    }
  }, [session, actorId, action, entityId, offset]);

  useEffect(() => {
    void loadAudit();
  }, [loadAudit]);

  return (
    <>
      <div className="page-header">
        <h1>Auditoría Inmutable (`audit.audit_logs` — {total})</h1>
        <button className="btn btn-secondary" onClick={() => void loadAudit()}>
          Actualizar
        </button>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <div className="card">
        <div className="form-grid" style={{ marginBottom: 14 }}>
          <div className="field">
            <label>Actor ID</label>
            <input value={actorId} onChange={(e) => { setOffset(0); setActorId(e.target.value); }} />
          </div>
          <div className="field">
            <label>Acción</label>
            <input value={action} onChange={(e) => { setOffset(0); setAction(e.target.value); }} placeholder="entity.create" />
          </div>
          <div className="field">
            <label>Resource / Entity ID</label>
            <input value={entityId} onChange={(e) => { setOffset(0); setEntityId(e.target.value); }} />
          </div>
        </div>

        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Actor / Delegado</th>
                <th>Acción</th>
                <th>Recurso</th>
                <th>Decisión</th>
                <th>Contexto</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.id}>
                  <td className="mono">{new Date(item.created_at).toLocaleString()}</td>
                  <td className="mono">
                    {item.actor_type}:{item.actor_id}
                    {item.delegated_by_user_id ? ` (by ${item.delegated_by_user_id})` : ""}
                  </td>
                  <td className="mono">{item.action}</td>
                  <td className="mono">{item.resource_type}:{item.resource_id || "—"}</td>
                  <td>
                    <span className={item.decision === "allow" ? "badge risk-0" : "badge risk-3"}>
                      {item.decision}
                    </span>
                  </td>
                  <td className="mono">{JSON.stringify(item.context_json)}</td>
                </tr>
              ))}
              {items.length === 0 && (
                <tr>
                  <td colSpan={6} className="muted">Sin eventos de auditoría.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>

        <div className="row-actions" style={{ marginTop: 14 }}>
          <button
            className="btn btn-secondary"
            disabled={offset === 0}
            onClick={() => setOffset(Math.max(0, offset - limit))}
          >
            Anterior
          </button>
          <button
            className="btn btn-secondary"
            disabled={offset + limit >= total}
            onClick={() => setOffset(offset + limit)}
          >
            Siguiente
          </button>
        </div>
      </div>
    </>
  );
}

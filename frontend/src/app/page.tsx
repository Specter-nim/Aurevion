"use client";

import Link from "next/link";
import React, { useCallback, useEffect, useState } from "react";
import { useSession } from "@/context/SessionContext";
import { ApiError, api } from "@/lib/api";
import type { AuditLogItem, HealthDbResponse } from "@/lib/types";

export default function DashboardPage() {
  const { session } = useSession();
  const [health, setHealth] = useState<HealthDbResponse | null>(null);
  const [entityCount, setEntityCount] = useState<number>(0);
  const [openCaseCount, setOpenCaseCount] = useState<number>(0);
  const [pendingDraftCount, setPendingDraftCount] = useState<number>(0);
  const [auditLogs, setAuditLogs] = useState<AuditLogItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState<boolean>(false);

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [h, ents, cases, drafts, audits] = await Promise.all([
        api.healthDb(),
        api.listEntities(session, { limit: 1 }),
        api.listCases(session, { status: "open", limit: 1 }),
        api.listAgentDrafts(session, { status: "pending", limit: 1 }),
        api.listAuditLogs(session, { limit: 8 }),
      ]);
      setHealth(h);
      setEntityCount(ents.total);
      setOpenCaseCount(cases.total);
      setPendingDraftCount(drafts.total);
      setAuditLogs(audits.items);
    } catch (err) {
      if (err instanceof ApiError) {
        setError(`[${err.status}] ${err.message}`);
      } else {
        setError("Error inesperado consultando la API.");
      }
    } finally {
      setLoading(false);
    }
  }, [session]);

  useEffect(() => {
    void loadDashboard();
  }, [loadDashboard]);

  return (
    <>
      <div className="page-header">
        <div>
          <h1>Dashboard Operativo</h1>
          <div className="muted">API: {api.baseUrl}</div>
        </div>
        <button className="btn" onClick={() => void loadDashboard()} disabled={loading}>
          {loading ? "Actualizando..." : "Actualizar"}
        </button>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <div className="grid-4">
        <div className="card">
          <div className="muted">Estado PostgreSQL (/health/db)</div>
          <div className="kpi-val">
            {health?.database.connected ? (
              <span className="badge risk-0">CONECTADO</span>
            ) : (
              <span className="badge risk-3">SIN CONEXIÓN</span>
            )}
          </div>
          {health?.database.pool_max && (
            <div className="muted mono" style={{ marginTop: 8 }}>
              Pool {health.database.pool_min}-{health.database.pool_max}
            </div>
          )}
        </div>
        <div className="card">
          <div className="muted">Entidades Activas</div>
          <div className="kpi-val">{entityCount}</div>
          <Link href="/entities" className="muted">
            Gestionar entidades →
          </Link>
        </div>
        <div className="card">
          <div className="muted">Casos KYC Abiertos</div>
          <div className="kpi-val">{openCaseCount}</div>
          <Link href="/cases" className="muted">
            Ver casos →
          </Link>
        </div>
        <div className="card">
          <div className="muted">Borradores HITL Pendientes</div>
          <div className="kpi-val">{pendingDraftCount}</div>
          <Link href="/agents" className="muted">
            Revisar bandeja HITL →
          </Link>
        </div>
      </div>

      <div className="card">
        <h2>Accesos Rápidos</h2>
        <div className="row-actions">
          <Link href="/entities" className="btn btn-secondary">Alta Entidad / Relación</Link>
          <Link href="/graph" className="btn btn-secondary">Explorar Grafo CYCLE</Link>
          <Link href="/search" className="btn btn-secondary">Búsqueda Híbrida RRF</Link>
          <Link href="/agents" className="btn btn-secondary">Investigar con Agente KYC</Link>
          <Link href="/audit" className="btn btn-secondary">Auditoría Inmutable</Link>
        </div>
      </div>

      <div className="card">
        <h2>Últimos Eventos de Auditoría</h2>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Fecha</th>
                <th>Actor</th>
                <th>Acción</th>
                <th>Recurso</th>
                <th>Decisión</th>
              </tr>
            </thead>
            <tbody>
              {auditLogs.map((log) => (
                <tr key={log.id}>
                  <td className="mono">{new Date(log.created_at).toLocaleString()}</td>
                  <td>{log.actor_id}</td>
                  <td className="mono">{log.action}</td>
                  <td className="mono">{log.resource_type}</td>
                  <td>
                    <span className={log.decision === "allow" ? "badge risk-0" : "badge risk-3"}>
                      {log.decision}
                    </span>
                  </td>
                </tr>
              ))}
              {auditLogs.length === 0 && (
                <tr>
                  <td colSpan={5} className="muted">Sin registros para el tenant activo.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </>
  );
}

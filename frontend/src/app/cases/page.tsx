"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useSession } from "@/context/SessionContext";
import { ApiError, api } from "@/lib/api";
import type { CaseItem } from "@/lib/types";

export default function CasesPage() {
  const { session, canWrite } = useSession();
  const [cases, setCases] = useState<CaseItem[]>([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [caseCode, setCaseCode] = useState("");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [priority, setPriority] = useState(2);
  const [linkCaseId, setLinkCaseId] = useState("");
  const [linkEntityId, setLinkEntityId] = useState("");
  const [linkRole, setLinkRole] = useState("subject");
  const [feedback, setFeedback] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadCases = useCallback(async () => {
    setError(null);
    try {
      const res = await api.listCases(session, {
        status: statusFilter || undefined,
        limit: 50,
      });
      setCases(res.items);
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error cargando casos");
    }
  }, [session, statusFilter]);

  useEffect(() => {
    void loadCases();
  }, [loadCases]);

  const handleCreateCase = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setFeedback(null);
    try {
      const created = await api.createCase(session, {
        case_code: caseCode,
        title,
        description,
        priority,
      });
      setCaseCode("");
      setTitle("");
      setDescription("");
      setFeedback(`Caso creado: ${created.case_code} (${created.id})`);
      await loadCases();
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error creando caso");
    }
  };

  const handleLink = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setFeedback(null);
    try {
      await api.linkEntityToCase(session, linkCaseId, {
        entity_id: linkEntityId,
        role_in_case: linkRole,
      });
      setFeedback("Entidad vinculada correctamente al caso.");
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error vinculando entidad");
    }
  };

  const handleStatusChange = async (caseId: string, nextStatus: string) => {
    setError(null);
    setFeedback(null);
    try {
      await api.updateCase(session, caseId, { status: nextStatus });
      setFeedback(`Estado actualizado a ${nextStatus}`);
      await loadCases();
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error actualizando caso");
    }
  };

  return (
    <>
      <div className="page-header">
        <h1>Casos de Investigación KYC</h1>
        <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">Todos los estados</option>
          <option value="open">open</option>
          <option value="in_review">in_review</option>
          <option value="closed">closed</option>
        </select>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {feedback && <div className="alert alert-ok">{feedback}</div>}

      <div className="grid-2">
        <form className="card" onSubmit={(e) => void handleCreateCase(e)}>
          <h2>Nuevo Caso KYC</h2>
          <div className="form-grid">
            <div className="field">
              <label>Código</label>
              <input value={caseCode} onChange={(e) => setCaseCode(e.target.value)} placeholder="KYC-2026-001" required />
            </div>
            <div className="field">
              <label>Título</label>
              <input value={title} onChange={(e) => setTitle(e.target.value)} required />
            </div>
            <div className="field">
              <label>Prioridad (0-3)</label>
              <input type="number" min={0} max={3} value={priority} onChange={(e) => setPriority(Number(e.target.value))} />
            </div>
            <div className="field">
              <label>Descripción</label>
              <input value={description} onChange={(e) => setDescription(e.target.value)} />
            </div>
            <button className="btn" type="submit" disabled={!canWrite}>Crear Caso</button>
          </div>
        </form>

        <form className="card" onSubmit={(e) => void handleLink(e)}>
          <h2>Vincular Entidad a Caso</h2>
          <div className="form-grid">
            <div className="field">
              <label>UUID Caso</label>
              <input value={linkCaseId} onChange={(e) => setLinkCaseId(e.target.value)} required />
            </div>
            <div className="field">
              <label>UUID Entidad</label>
              <input value={linkEntityId} onChange={(e) => setLinkEntityId(e.target.value)} required />
            </div>
            <div className="field">
              <label>Rol en Caso</label>
              <input value={linkRole} onChange={(e) => setLinkRole(e.target.value)} required />
            </div>
            <button className="btn" type="submit" disabled={!canWrite}>Vincular</button>
          </div>
        </form>
      </div>

      <div className="card">
        <h2>Listado de Casos ({cases.length})</h2>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>UUID</th>
                <th>Código</th>
                <th>Título</th>
                <th>Estado</th>
                <th>Prioridad</th>
                <th>Cambiar Estado</th>
              </tr>
            </thead>
            <tbody>
              {cases.map((c) => (
                <tr key={c.id}>
                  <td className="mono">{c.id}</td>
                  <td className="mono">{c.case_code}</td>
                  <td>{c.title}</td>
                  <td><span className="badge risk-1">{c.status}</span></td>
                  <td><span className={`badge risk-${c.priority}`}>P{c.priority}</span></td>
                  <td className="row-actions">
                    <button className="btn btn-secondary" disabled={!canWrite} onClick={() => void handleStatusChange(c.id, "in_review")}>
                      En Revisión
                    </button>
                    <button className="btn btn-ok" disabled={!canWrite} onClick={() => void handleStatusChange(c.id, "closed")}>
                      Cerrar
                    </button>
                  </td>
                </tr>
              ))}
              {cases.length === 0 && (
                <tr>
                  <td colSpan={6} className="muted">Sin casos para el tenant activo.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </>
  );
}

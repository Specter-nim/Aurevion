"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useSession } from "@/context/SessionContext";
import { ApiError, api } from "@/lib/api";
import type { AgentDraftItem } from "@/lib/types";

export default function AgentsPage() {
  const { session, canWrite, canApprove } = useSession();
  const [entityId, setEntityId] = useState("");
  const [caseId, setCaseId] = useState("");
  const [query, setQuery] = useState("");
  const [maxDepth, setMaxDepth] = useState(3);
  const [draftType, setDraftType] = useState<"risk_summary" | "case_note">("risk_summary");
  const [statusFilter, setStatusFilter] = useState("pending");
  const [drafts, setDrafts] = useState<AgentDraftItem[]>([]);
  const [rejectReasons, setRejectReasons] = useState<Record<string, string>>({});
  const [feedback, setFeedback] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [running, setRunning] = useState(false);

  const loadDrafts = useCallback(async () => {
    setError(null);
    try {
      const res = await api.listAgentDrafts(session, {
        status: statusFilter || undefined,
        limit: 50,
      });
      setDrafts(res.items);
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error cargando borradores");
    }
  }, [session, statusFilter]);

  useEffect(() => {
    void loadDrafts();
  }, [loadDrafts]);

  const handleInvestigate = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setFeedback(null);
    setRunning(true);
    try {
      const res = await api.investigateKyc(session, {
        entity_id: entityId.trim(),
        case_id: caseId.trim() || null,
        query: query.trim() || undefined,
        max_depth: maxDepth,
        draft_type: draftType,
      });
      setFeedback(
        `Investigación completada (${res.provider}, ${res.elapsed_ms} ms). Borrador ${res.draft.id} en estado ${res.draft.status}.`
      );
      await loadDrafts();
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error ejecutando agente KYC");
    } finally {
      setRunning(false);
    }
  };

  const handleApprove = async (draftId: string) => {
    setError(null);
    setFeedback(null);
    try {
      const updated = await api.approveDraft(session, draftId, {
        apply_changes: true,
        review_note: `Approved by ${session.actorId}`,
      });
      setFeedback(`Borrador ${updated.id} aprobado y aplicado atómicamente.`);
      await loadDrafts();
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error aprobando borrador");
    }
  };

  const handleReject = async (draftId: string) => {
    const reason = (rejectReasons[draftId] || "").trim();
    if (reason.length < 3) {
      setError("Debes ingresar un motivo de rechazo (mínimo 3 caracteres).");
      return;
    }
    setError(null);
    setFeedback(null);
    try {
      const updated = await api.rejectDraft(session, draftId, { reason });
      setFeedback(`Borrador ${updated.id} rechazado.`);
      await loadDrafts();
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error rechazando borrador");
    }
  };

  return (
    <>
      <div className="page-header">
        <h1>Agente KYC Read-Only y Bandeja HITL</h1>
        <div className="muted">
          Permiso de aprobación ({session.actorRole}): {canApprove ? "HABILITADO" : "SOLO LECTURA / ANALISTA"}
        </div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {feedback && <div className="alert alert-ok">{feedback}</div>}

      <form className="card" onSubmit={(e) => void handleInvestigate(e)}>
        <h2>Lanzar Investigación KYC</h2>
        <div className="form-grid">
          <div className="field">
            <label>UUID Entidad</label>
            <input value={entityId} onChange={(e) => setEntityId(e.target.value)} required />
          </div>
          <div className="field">
            <label>UUID Caso (opcional)</label>
            <input value={caseId} onChange={(e) => setCaseId(e.target.value)} />
          </div>
          <div className="field">
            <label>Consulta Evidencia (opcional)</label>
            <input value={query} onChange={(e) => setQuery(e.target.value)} />
          </div>
          <div className="field">
            <label>Profundidad (1..3)</label>
            <input type="number" min={1} max={3} value={maxDepth} onChange={(e) => setMaxDepth(Number(e.target.value))} />
          </div>
          <div className="field">
            <label>Tipo Borrador</label>
            <select value={draftType} onChange={(e) => setDraftType(e.target.value as "risk_summary" | "case_note")}>
              <option value="risk_summary">risk_summary</option>
              <option value="case_note">case_note</option>
            </select>
          </div>
          <button className="btn" type="submit" disabled={!canWrite || running}>
            {running ? "Investigando..." : "Ejecutar Agente KYC"}
          </button>
        </div>
      </form>

      <div className="card">
        <div className="page-header" style={{ marginBottom: 12 }}>
          <h2>Bandeja `ai.agent_drafts` ({drafts.length})</h2>
          <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">Todos</option>
            <option value="pending">pending_approval</option>
            <option value="approved">approved</option>
            <option value="rejected">rejected</option>
          </select>
        </div>

        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {drafts.map((draft) => {
            const summary = String(draft.payload.summary || "");
            const toolCalls = Array.isArray(draft.payload.tool_calls) ? draft.payload.tool_calls : [];
            const isPending = draft.status === "pending_approval";
            return (
              <div key={draft.id} className="card" style={{ background: "var(--surface-2)" }}>
                <div className="page-header">
                  <div>
                    <span className={`badge ${isPending ? "risk-1" : draft.status === "approved" ? "risk-0" : "risk-3"}`}>
                      {draft.status}
                    </span>{" "}
                    <strong>{draft.draft_type}</strong>{" "}
                    <span className="mono muted">{draft.id}</span>
                  </div>
                  <div className="muted mono">
                    Solicitado por: {draft.requested_by} {draft.reviewed_by ? `| Revisado por: ${draft.reviewed_by}` : ""}
                  </div>
                </div>
                <p style={{ margin: "10px 0" }}>{summary}</p>
                <div className="mono muted">Evidencias ({draft.evidence_ids.length}): {draft.evidence_ids.join(", ")}</div>
                <div className="mono muted" style={{ marginTop: 4 }}>
                  Herramientas ejecutadas: {toolCalls.length}
                </div>
                {isPending && (
                  <div className="row-actions" style={{ marginTop: 12, alignItems: "center" }}>
                    <button
                      className="btn btn-ok"
                      disabled={!canApprove}
                      onClick={() => void handleApprove(draft.id)}
                    >
                      Aprobar y Aplicar (HITL)
                    </button>
                    <input
                      placeholder="Motivo de rechazo..."
                      value={rejectReasons[draft.id] || ""}
                      onChange={(e) =>
                        setRejectReasons({ ...rejectReasons, [draft.id]: e.target.value })
                      }
                    />
                    <button
                      className="btn btn-danger"
                      disabled={!canApprove}
                      onClick={() => void handleReject(draft.id)}
                    >
                      Rechazar
                    </button>
                  </div>
                )}
              </div>
            );
          })}
          {drafts.length === 0 && <div className="muted">Sin borradores para este filtro.</div>}
        </div>
      </div>
    </>
  );
}

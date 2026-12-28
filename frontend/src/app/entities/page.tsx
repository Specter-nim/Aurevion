"use client";

import React, { useCallback, useEffect, useState } from "react";
import { useSession } from "@/context/SessionContext";
import { ApiError, api } from "@/lib/api";
import type { EntityItem } from "@/lib/types";

const ENTITY_TYPES = [
  "organization",
  "supplier",
  "person",
  "beneficial_owner",
  "contract",
  "account",
  "location",
  "incident",
];

export default function EntitiesPage() {
  const { session, canWrite } = useSession();
  const [items, setItems] = useState<EntityItem[]>([]);
  const [total, setTotal] = useState(0);
  const [filterType, setFilterType] = useState("");
  const [filterRisk, setFilterRisk] = useState("");
  const [filterStatus, setFilterStatus] = useState("");
  const [newName, setNewName] = useState("");
  const [newType, setNewType] = useState("supplier");
  const [newRisk, setNewRisk] = useState(1);
  const [newCountry, setNewCountry] = useState("ES");
  const [relSource, setRelSource] = useState("");
  const [relTarget, setRelTarget] = useState("");
  const [relType, setRelType] = useState("OWNS");
  const [relRisk, setRelRisk] = useState(2);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const loadEntities = useCallback(async () => {
    setError(null);
    try {
      const res = await api.listEntities(session, {
        entity_type: filterType || undefined,
        risk_level: filterRisk !== "" ? Number(filterRisk) : undefined,
        status: filterStatus || undefined,
        limit: 50,
      });
      setItems(res.items);
      setTotal(res.total);
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error cargando entidades");
    }
  }, [session, filterType, filterRisk, filterStatus]);

  useEffect(() => {
    void loadEntities();
  }, [loadEntities]);

  const handleCreateEntity = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setFeedback(null);
    try {
      const created = await api.createEntity(session, {
        entity_type: newType,
        canonical_name: newName,
        risk_level: newRisk,
        classification_level: 2,
        attributes: newCountry ? { country: newCountry } : {},
      });
      setNewName("");
      setFeedback(`Entidad creada: ${created.canonical_name} (${created.id})`);
      await loadEntities();
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error creando entidad");
    }
  };

  const handleCreateRelationship = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setFeedback(null);
    try {
      const created = await api.createRelationship(session, {
        source_entity_id: relSource,
        target_entity_id: relTarget,
        relation_type: relType,
        risk_level: relRisk,
      });
      setFeedback(`Relación ${created.relation_type} creada (${created.id})`);
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error creando relación");
    }
  };

  const handleDelete = async (id: string) => {
    setError(null);
    setFeedback(null);
    try {
      await api.deleteEntity(session, id);
      setFeedback(`Entidad ${id} archivada lógicamente.`);
      await loadEntities();
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error archivando entidad");
    }
  };

  return (
    <>
      <div className="page-header">
        <h1>Entidades y Relaciones KYC ({total})</h1>
        <button className="btn btn-secondary" onClick={() => void loadEntities()}>
          Recargar
        </button>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {feedback && <div className="alert alert-ok">{feedback}</div>}

      <div className="grid-2">
        <form className="card" onSubmit={(e) => void handleCreateEntity(e)}>
          <h2>Alta Rápida de Entidad KYC</h2>
          <div className="form-grid">
            <div className="field">
              <label>Nombre Canónico</label>
              <input value={newName} onChange={(e) => setNewName(e.target.value)} required />
            </div>
            <div className="field">
              <label>Tipo</label>
              <select value={newType} onChange={(e) => setNewType(e.target.value)}>
                {ENTITY_TYPES.map((t) => (
                  <option key={t} value={t}>{t}</option>
                ))}
              </select>
            </div>
            <div className="field">
              <label>Riesgo (0-3)</label>
              <input
                type="number"
                min={0}
                max={3}
                value={newRisk}
                onChange={(e) => setNewRisk(Number(e.target.value))}
              />
            </div>
            <div className="field">
              <label>País (JSONB)</label>
              <input value={newCountry} onChange={(e) => setNewCountry(e.target.value)} />
            </div>
            <button className="btn" type="submit" disabled={!canWrite}>
              Crear Entidad
            </button>
          </div>
        </form>

        <form className="card" onSubmit={(e) => void handleCreateRelationship(e)}>
          <h2>Alta de Relación Dirigida</h2>
          <div className="form-grid">
            <div className="field">
              <label>UUID Origen</label>
              <input value={relSource} onChange={(e) => setRelSource(e.target.value)} required />
            </div>
            <div className="field">
              <label>UUID Destino</label>
              <input value={relTarget} onChange={(e) => setRelTarget(e.target.value)} required />
            </div>
            <div className="field">
              <label>Tipo Relación</label>
              <input value={relType} onChange={(e) => setRelType(e.target.value)} required />
            </div>
            <div className="field">
              <label>Riesgo (0-3)</label>
              <input
                type="number"
                min={0}
                max={3}
                value={relRisk}
                onChange={(e) => setRelRisk(Number(e.target.value))}
              />
            </div>
            <button className="btn" type="submit" disabled={!canWrite}>
              Crear Relación
            </button>
          </div>
        </form>
      </div>

      <div className="card">
        <h2>Catálogo de Entidades</h2>
        <div className="form-grid" style={{ marginBottom: 14 }}>
          <div className="field">
            <label>Filtrar Tipo</label>
            <select value={filterType} onChange={(e) => setFilterType(e.target.value)}>
              <option value="">Todos</option>
              {ENTITY_TYPES.map((t) => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>
          </div>
          <div className="field">
            <label>Filtrar Riesgo</label>
            <select value={filterRisk} onChange={(e) => setFilterRisk(e.target.value)}>
              <option value="">Todos</option>
              <option value="0">0 - Bajo</option>
              <option value="1">1 - Medio</option>
              <option value="2">2 - Alto</option>
              <option value="3">3 - Crítico</option>
            </select>
          </div>
          <div className="field">
            <label>Estado</label>
            <select value={filterStatus} onChange={(e) => setFilterStatus(e.target.value)}>
              <option value="">Todos</option>
              <option value="active">active</option>
              <option value="archived">archived</option>
            </select>
          </div>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>UUID</th>
                <th>Nombre</th>
                <th>Tipo</th>
                <th>Riesgo</th>
                <th>Atributos</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {items.map((item) => (
                <tr key={item.id}>
                  <td className="mono">{item.id}</td>
                  <td>{item.canonical_name}</td>
                  <td>{item.entity_type}</td>
                  <td>
                    <span className={`badge risk-${item.risk_level}`}>Nivel {item.risk_level}</span>
                  </td>
                  <td className="mono">{JSON.stringify(item.attributes)}</td>
                  <td>
                    <button
                      className="btn btn-danger"
                      onClick={() => void handleDelete(item.id)}
                      disabled={!canWrite}
                    >
                      Archivar
                    </button>
                  </td>
                </tr>
              ))}
              {items.length === 0 && (
                <tr>
                  <td colSpan={6} className="muted">Sin entidades registradas.</td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </>
  );
}

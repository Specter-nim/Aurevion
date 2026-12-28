"use client";

import React, { useMemo, useState } from "react";
import { useSession } from "@/context/SessionContext";
import { ApiError, api } from "@/lib/api";
import type { GraphNode, GraphTraverseResponse } from "@/lib/types";

const RISK_COLORS: Record<number, string> = {
  0: "#22c55e",
  1: "#f59e0b",
  2: "#f97316",
  3: "#ef4444",
};

export default function GraphPage() {
  const { session } = useSession();
  const [rootEntityId, setRootEntityId] = useState("");
  const [maxDepth, setMaxDepth] = useState(3);
  const [direction, setDirection] = useState<"outbound" | "inbound" | "both">("both");
  const [relTypes, setRelTypes] = useState("");
  const [riskLevels, setRiskLevels] = useState("");
  const [result, setResult] = useState<GraphTraverseResponse | null>(null);
  const [selectedNode, setSelectedNode] = useState<GraphNode | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleTraverse = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const parsedRelTypes = relTypes
        .split(",")
        .map((v) => v.trim())
        .filter(Boolean);
      const parsedRisks = riskLevels
        .split(",")
        .map((v) => v.trim())
        .filter(Boolean)
        .map((v) => Number(v))
        .filter((v) => !Number.isNaN(v));

      const data = await api.traverseGraph(session, {
        root_entity_id: rootEntityId.trim(),
        max_depth: maxDepth,
        max_nodes: 200,
        direction,
        rel_types: parsedRelTypes.length > 0 ? parsedRelTypes : undefined,
        risk_levels: parsedRisks.length > 0 ? parsedRisks : undefined,
      });
      setResult(data);
      setSelectedNode(data.nodes[0] || null);
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error recorriendo grafo");
    } finally {
      setLoading(false);
    }
  };

  const positions = useMemo(() => {
    const map = new Map<string, { x: number; y: number }>();
    if (!result) return map;
    const cx = 380;
    const cy = 230;
    const byDepth = new Map<number, GraphNode[]>();
    for (const node of result.nodes) {
      const list = byDepth.get(node.depth) || [];
      list.push(node);
      byDepth.set(node.depth, list);
    }
    for (const [depth, list] of byDepth.entries()) {
      if (depth === 0) {
        map.set(list[0].id, { x: cx, y: cy });
        continue;
      }
      const radius = Math.min(85 * depth, 200);
      list.forEach((node, idx) => {
        const angle = (2 * Math.PI * idx) / list.length - Math.PI / 2;
        map.set(node.id, {
          x: cx + radius * Math.cos(angle),
          y: cy + radius * Math.sin(angle),
        });
      });
    }
    return map;
  }, [result]);

  return (
    <>
      <div className="page-header">
        <h1>Explorador de Grafos (`WITH RECURSIVE ... CYCLE`)</h1>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      <form className="card" onSubmit={(e) => void handleTraverse(e)}>
        <div className="form-grid">
          <div className="field">
            <label>UUID Entidad Raíz</label>
            <input value={rootEntityId} onChange={(e) => setRootEntityId(e.target.value)} required />
          </div>
          <div className="field">
            <label>Profundidad (1..4)</label>
            <input
              type="number"
              min={1}
              max={4}
              value={maxDepth}
              onChange={(e) => setMaxDepth(Number(e.target.value))}
            />
          </div>
          <div className="field">
            <label>Dirección</label>
            <select value={direction} onChange={(e) => setDirection(e.target.value as "outbound" | "inbound" | "both")}>
              <option value="both">both</option>
              <option value="outbound">outbound</option>
              <option value="inbound">inbound</option>
            </select>
          </div>
          <div className="field">
            <label>Tipos Relación (coma)</label>
            <input value={relTypes} onChange={(e) => setRelTypes(e.target.value)} placeholder="OWNS,SUPPLIES" />
          </div>
          <div className="field">
            <label>Niveles Riesgo (coma)</label>
            <input value={riskLevels} onChange={(e) => setRiskLevels(e.target.value)} placeholder="2,3" />
          </div>
          <button className="btn" type="submit" disabled={loading}>
            {loading ? "Recorriendo..." : "Ejecutar Recorrido"}
          </button>
        </div>
      </form>

      {result && (
        <>
          {result.cycles_detected > 0 && (
            <div className="alert alert-warn">
              Alerta KYC: se detectaron <strong>{result.cycles_detected}</strong> ciclo(s) en el subgrafo.
            </div>
          )}

          <div className="grid-4">
            <div className="card"><div className="muted">Nodos</div><div className="kpi-val">{result.nodes.length}</div></div>
            <div className="card"><div className="muted">Aristas</div><div className="kpi-val">{result.edges.length}</div></div>
            <div className="card"><div className="muted">Profundidad / Truncado</div><div className="kpi-val">{result.depth_reached} / {result.truncated ? "Sí" : "No"}</div></div>
            <div className="card"><div className="muted">Latencia (ms)</div><div className="kpi-val">{result.elapsed_ms}</div></div>
          </div>

          <div className="graph-layout">
            <div className="card">
              <svg viewBox="0 0 760 460" className="graph-svg">
                <defs>
                  <marker id="arrow" viewBox="0 0 10 10" refX="22" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                    <path d="M 0 0 L 10 5 L 0 10 z" fill="#64748b" />
                  </marker>
                </defs>
                {result.edges.map((edge) => {
                  const p1 = positions.get(edge.source_entity_id);
                  const p2 = positions.get(edge.target_entity_id);
                  if (!p1 || !p2) return null;
                  const mx = (p1.x + p2.x) / 2;
                  const my = (p1.y + p2.y) / 2;
                  return (
                    <g key={edge.id}>
                      <line
                        x1={p1.x}
                        y1={p1.y}
                        x2={p2.x}
                        y2={p2.y}
                        stroke={edge.risk_level >= 2 ? "#f97316" : "#475569"}
                        strokeWidth={edge.risk_level >= 3 ? 2.5 : 1.5}
                        markerEnd="url(#arrow)"
                      />
                      <text x={mx} y={my - 4} fill="#94a3b8" fontSize="10" textAnchor="middle">
                        {edge.relation_type}
                      </text>
                    </g>
                  );
                })}
                {result.nodes.map((node) => {
                  const pos = positions.get(node.id);
                  if (!pos) return null;
                  const isSelected = selectedNode?.id === node.id;
                  return (
                    <g
                      key={node.id}
                      style={{ cursor: "pointer" }}
                      onClick={() => setSelectedNode(node)}
                    >
                      <circle
                        cx={pos.x}
                        cy={pos.y}
                        r={node.depth === 0 ? 18 : 14}
                        fill={RISK_COLORS[node.risk_level] || "#38bdf8"}
                        stroke={isSelected ? "#ffffff" : "#0b0f17"}
                        strokeWidth={isSelected ? 3 : 2}
                      />
                      <text x={pos.x} y={pos.y + 28} fill="#e5edf8" fontSize="11" textAnchor="middle">
                        {node.canonical_name.slice(0, 20)}
                      </text>
                    </g>
                  );
                })}
              </svg>
            </div>

            <div className="card">
              <h2>Detalle del Nodo</h2>
              {selectedNode ? (
                <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                  <div><strong>{selectedNode.canonical_name}</strong></div>
                  <div className="mono muted">{selectedNode.id}</div>
                  <div>Tipo: <strong>{selectedNode.entity_type}</strong></div>
                  <div>Profundidad: <strong>{selectedNode.depth}</strong></div>
                  <div>
                    Riesgo: <span className={`badge risk-${selectedNode.risk_level}`}>Nivel {selectedNode.risk_level}</span>
                  </div>
                  <div className="mono">{JSON.stringify(selectedNode.attributes, null, 2)}</div>
                </div>
              ) : (
                <div className="muted">Selecciona un nodo en el grafo.</div>
              )}
            </div>
          </div>
        </>
      )}
    </>
  );
}

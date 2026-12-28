"use client";

import React, { useState } from "react";
import { useSession } from "@/context/SessionContext";
import { ApiError, api } from "@/lib/api";
import type { SearchResponse } from "@/lib/types";

export default function SearchPage() {
  const { session, canWrite } = useSession();
  const [docTitle, setDocTitle] = useState("");
  const [docLang, setDocLang] = useState<"spanish" | "english">("spanish");
  const [docClass, setDocClass] = useState(2);
  const [docContent, setDocContent] = useState("");
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState<"hybrid" | "fts" | "semantic">("hybrid");
  const [searchLang, setSearchLang] = useState<"both" | "spanish" | "english">("both");
  const [efSearch, setEfSearch] = useState(80);
  const [rrfK, setRrfK] = useState(60);
  const [results, setResults] = useState<SearchResponse | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleIngest = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setFeedback(null);
    try {
      const doc = await api.ingestDocument(session, {
        title: docTitle,
        language: docLang,
        content: docContent,
        classification_level: docClass,
      });
      const emb = await api.generateEmbedding(session, doc.id, 0);
      setDocTitle("");
      setDocContent("");
      setFeedback(`Documento ${doc.id} ingerido + embedding ${emb.dimensions}d (${emb.model_name}).`);
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error ingiriendo documento");
    }
  };

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    try {
      let res: SearchResponse;
      if (mode === "fts") {
        res = await api.searchFts(session, { query, lang: searchLang, limit: 15 });
      } else if (mode === "semantic") {
        res = await api.searchSemantic(session, { query, lang: searchLang, ef_search: efSearch, limit: 15 });
      } else {
        res = await api.searchHybrid(session, {
          query,
          lang: searchLang,
          ef_search: efSearch,
          rrf_k: rrfK,
          limit: 15,
        });
      }
      setResults(res);
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error ejecutando búsqueda");
    }
  };

  return (
    <>
      <div className="page-header">
        <h1>Búsqueda Híbrida (FTS + pgvector HNSW + RRF) y Documentos</h1>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {feedback && <div className="alert alert-ok">{feedback}</div>}

      <form className="card" onSubmit={(e) => void handleIngest(e)}>
        <h2>Ingesta de Evidencia + Embedding 768d</h2>
        <div className="form-grid">
          <div className="field">
            <label>Título</label>
            <input value={docTitle} onChange={(e) => setDocTitle(e.target.value)} required />
          </div>
          <div className="field">
            <label>Idioma</label>
            <select value={docLang} onChange={(e) => setDocLang(e.target.value as "spanish" | "english")}>
              <option value="spanish">spanish</option>
              <option value="english">english</option>
            </select>
          </div>
          <div className="field">
            <label>Clasificación (0..3)</label>
            <input type="number" min={0} max={3} value={docClass} onChange={(e) => setDocClass(Number(e.target.value))} />
          </div>
        </div>
        <div className="field" style={{ marginTop: 10 }}>
          <label>Contenido del Documento</label>
          <textarea rows={3} value={docContent} onChange={(e) => setDocContent(e.target.value)} required />
        </div>
        <div style={{ marginTop: 10 }}>
          <button className="btn" type="submit" disabled={!canWrite}>
            Ingerir y Generar Embedding 768d
          </button>
        </div>
      </form>

      <form className="card" onSubmit={(e) => void handleSearch(e)}>
        <h2>Consola de Búsqueda</h2>
        <div className="form-grid">
          <div className="field">
            <label>Consulta</label>
            <input value={query} onChange={(e) => setQuery(e.target.value)} required />
          </div>
          <div className="field">
            <label>Modo</label>
            <select value={mode} onChange={(e) => setMode(e.target.value as "hybrid" | "fts" | "semantic")}>
              <option value="hybrid">Hybrid RRF</option>
              <option value="fts">FTS Bilingüe</option>
              <option value="semantic">Semantic HNSW</option>
            </select>
          </div>
          <div className="field">
            <label>Idioma</label>
            <select value={searchLang} onChange={(e) => setSearchLang(e.target.value as "both" | "spanish" | "english")}>
              <option value="both">both</option>
              <option value="spanish">spanish</option>
              <option value="english">english</option>
            </select>
          </div>
          <div className="field">
            <label>hnsw.ef_search (40..120)</label>
            <input type="number" min={40} max={120} value={efSearch} onChange={(e) => setEfSearch(Number(e.target.value))} />
          </div>
          <div className="field">
            <label>RRF k</label>
            <input type="number" min={1} max={1000} value={rrfK} onChange={(e) => setRrfK(Number(e.target.value))} />
          </div>
          <button className="btn" type="submit">Buscar</button>
        </div>
      </form>

      {results && (
        <div className="card">
          <h2>Resultados ({results.total})</h2>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Documento</th>
                  <th>Modos</th>
                  <th>FTS</th>
                  <th>Vector</th>
                  <th>RRF</th>
                  <th>Clasificación</th>
                </tr>
              </thead>
              <tbody>
                {results.items.map((item) => (
                  <tr key={item.document_id}>
                    <td>
                      <div><strong>{item.title}</strong></div>
                      <div className="muted">{item.snippet}</div>
                      <div className="mono muted">{item.document_id}</div>
                    </td>
                    <td className="mono">{item.matched_modes.join(", ")}</td>
                    <td className="mono">{item.fts_score !== null ? item.fts_score.toFixed(4) : "—"}</td>
                    <td className="mono">{item.vector_score !== null ? item.vector_score.toFixed(4) : "—"}</td>
                    <td className="mono">{item.rrf_score !== null ? item.rrf_score.toFixed(6) : "—"}</td>
                    <td><span className={`badge risk-${item.classification_level}`}>C{item.classification_level}</span></td>
                  </tr>
                ))}
                {results.items.length === 0 && (
                  <tr>
                    <td colSpan={6} className="muted">Sin coincidencias.</td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </>
  );
}

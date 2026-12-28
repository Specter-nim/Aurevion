"use client";

import { useRouter } from "next/navigation";
import React, { useState } from "react";
import { useSession } from "@/context/SessionContext";
import { ApiError, api } from "@/lib/api";

export default function LoginPage() {
  const router = useRouter();
  const { session, applyJwtLogin } = useSession();
  const [tenantId, setTenantId] = useState(session.tenantId);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);
    try {
      const tokens = await api.login({
        tenant_id: tenantId.trim(),
        email: email.trim(),
        password,
      });
      applyJwtLogin(tokens);
      router.push("/");
    } catch (err) {
      setError(err instanceof ApiError ? `[${err.status}] ${err.message}` : "Error autenticando");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: 460 }}>
      <div className="page-header" style={{ marginBottom: 16 }}>
        <h1>Autenticación JWT (HS256)</h1>
      </div>

      {error && <div className="alert alert-error" style={{ marginBottom: 12 }}>{error}</div>}

      <form className="card" onSubmit={(e) => void handleSubmit(e)}>
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          <div className="field">
            <label>Tenant UUID</label>
            <input value={tenantId} onChange={(e) => setTenantId(e.target.value)} required />
          </div>
          <div className="field">
            <label>Correo Corporativo</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="admin@aurevion.local"
              required
            />
          </div>
          <div className="field">
            <label>Contraseña</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              minLength={8}
              required
            />
          </div>
          <button className="btn" type="submit" disabled={loading}>
            {loading ? "Validando..." : "Iniciar Sesión"}
          </button>
        </div>
      </form>
    </div>
  );
}

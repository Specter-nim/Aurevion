"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import React from "react";
import { useSession } from "@/context/SessionContext";
import { api } from "@/lib/api";
import type { ActorRole } from "@/lib/types";

const NAV_ITEMS = [
  { href: "/", label: "Dashboard" },
  { href: "/entities", label: "Entidades" },
  { href: "/cases", label: "Casos KYC" },
  { href: "/graph", label: "Grafo CYCLE" },
  { href: "/search", label: "Búsqueda Híbrida" },
  { href: "/agents", label: "Agentes & HITL" },
  { href: "/audit", label: "Auditoría" },
  { href: "/login", label: "Acceso JWT" },
];

const ROLES: ActorRole[] = [
  "admin",
  "system_admin",
  "data_steward",
  "analyst_lead",
  "analyst",
  "reviewer",
  "viewer",
  "auditor_viewer",
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { session, updateField, clearJwtSession, isAuthenticatedJwt } = useSession();

  const handleLogout = async () => {
    if (session.refreshToken) {
      try {
        await api.logout(session, session.refreshToken);
      } catch {
        clearJwtSession();
        return;
      }
    }
    clearJwtSession();
  };

  return (
    <div className="shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-dot" />
          <div>
            <div className="brand-title">AUREVION</div>
            <div className="brand-sub">KYC Intelligence Console</div>
          </div>
        </div>
        <nav className="nav">
          {NAV_ITEMS.map((item) => {
            const active = pathname === item.href;
            return (
              <Link
                key={item.href}
                href={item.href}
                className={active ? "nav-link active" : "nav-link"}
              >
                {item.label}
              </Link>
            );
          })}
        </nav>
      </aside>
      <div className="main-area">
        <header className="topbar">
          {isAuthenticatedJwt ? (
            <div className="session-bar">
              <span className="badge risk-0">JWT ACTIVO</span>
              <span className="mono">{session.email || session.actorId}</span>
              <span className="badge risk-1">{session.actorRole}</span>
              <span className="mono muted">Tenant: {session.tenantId}</span>
              <button className="btn btn-secondary" onClick={() => void handleLogout()}>
                Cerrar Sesión
              </button>
              <button
                className="btn btn-secondary"
                onClick={() => updateField("authMode", "dev_headers")}
              >
                Modo Dev Headers
              </button>
            </div>
          ) : (
            <div className="session-bar">
              <span className="badge risk-1">DEV HEADERS</span>
              <label className="session-field">
                <span>X-Tenant-Id</span>
                <input
                  type="text"
                  value={session.tenantId}
                  onChange={(e) => updateField("tenantId", e.target.value)}
                  placeholder="UUID del tenant"
                />
              </label>
              <label className="session-field">
                <span>X-Actor-Id</span>
                <input
                  type="text"
                  value={session.actorId}
                  onChange={(e) => updateField("actorId", e.target.value)}
                />
              </label>
              <label className="session-field">
                <span>X-Actor-Role</span>
                <select
                  value={session.actorRole}
                  onChange={(e) => updateField("actorRole", e.target.value as ActorRole)}
                >
                  {ROLES.map((role) => (
                    <option key={role} value={role}>
                      {role}
                    </option>
                  ))}
                </select>
              </label>
              <Link href="/login" className="btn">
                Iniciar Sesión JWT
              </Link>
            </div>
          )}
        </header>
        <main className="content">{children}</main>
      </div>
    </div>
  );
}

"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import type { ActorRole, AuthMode, SessionConfig, TokenResponse } from "@/lib/types";

const STORAGE_KEY = "aurevion_local_session_v2";

const DEFAULT_SESSION: SessionConfig = {
  tenantId:
    process.env.NEXT_PUBLIC_DEFAULT_TENANT_ID ||
    "00000000-0000-0000-0000-000000000001",
  actorId: "analyst_local",
  actorRole: "analyst",
  authMode: "dev_headers",
};

interface SessionContextValue {
  session: SessionConfig;
  setSession: (next: SessionConfig) => void;
  updateField: <K extends keyof SessionConfig>(key: K, value: SessionConfig[K]) => void;
  applyJwtLogin: (tokens: TokenResponse) => void;
  clearJwtSession: () => void;
  canWrite: boolean;
  canApprove: boolean;
  isAuthenticatedJwt: boolean;
}

const SessionContext = createContext<SessionContextValue | null>(null);

export function SessionProvider({ children }: { children: React.ReactNode }) {
  const [session, setSessionState] = useState<SessionConfig>(DEFAULT_SESSION);

  useEffect(() => {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      if (raw) {
        const parsed = JSON.parse(raw) as Partial<SessionConfig>;
        if (parsed.tenantId && parsed.actorId && parsed.actorRole) {
          setSessionState({
            tenantId: parsed.tenantId,
            actorId: parsed.actorId,
            actorRole: parsed.actorRole as ActorRole,
            authMode: (parsed.authMode as AuthMode) || "dev_headers",
            accessToken: parsed.accessToken,
            refreshToken: parsed.refreshToken,
            email: parsed.email,
          });
        }
      }
    } catch {
      return;
    }
  }, []);

  const setSession = (next: SessionConfig) => {
    setSessionState(next);
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(next));
    } catch {
      return;
    }
  };

  const updateField = <K extends keyof SessionConfig>(
    key: K,
    value: SessionConfig[K]
  ) => {
    setSession({ ...session, [key]: value });
  };

  const applyJwtLogin = (tokens: TokenResponse) => {
    setSession({
      tenantId: tokens.user.tenant_id,
      actorId: tokens.user.id,
      actorRole: tokens.user.role,
      authMode: "jwt",
      accessToken: tokens.access_token,
      refreshToken: tokens.refresh_token,
      email: tokens.user.email,
    });
  };

  const clearJwtSession = () => {
    setSession({
      ...session,
      authMode: "dev_headers",
      accessToken: undefined,
      refreshToken: undefined,
      email: undefined,
    });
  };

  const canWrite =
    session.actorRole !== "auditor_viewer" && session.actorRole !== "viewer";
  const canApprove =
    session.actorRole === "admin" ||
    session.actorRole === "system_admin" ||
    session.actorRole === "reviewer" ||
    session.actorRole === "analyst_lead";
  const isAuthenticatedJwt = session.authMode === "jwt" && Boolean(session.accessToken);

  return (
    <SessionContext.Provider
      value={{
        session,
        setSession,
        updateField,
        applyJwtLogin,
        clearJwtSession,
        canWrite,
        canApprove,
        isAuthenticatedJwt,
      }}
    >
      {children}
    </SessionContext.Provider>
  );
}

export function useSession(): SessionContextValue {
  const ctx = useContext(SessionContext);
  if (!ctx) {
    throw new Error("useSession must be used inside SessionProvider");
  }
  return ctx;
}

"use client";

import React, { createContext, useContext, useEffect, useState } from "react";
import type { ActorRole, SessionConfig } from "@/lib/types";

const STORAGE_KEY = "aurevion_local_session_v1";

const DEFAULT_SESSION: SessionConfig = {
  tenantId:
    process.env.NEXT_PUBLIC_DEFAULT_TENANT_ID ||
    "00000000-0000-0000-0000-000000000001",
  actorId: "analyst_local",
  actorRole: "analyst",
};

interface SessionContextValue {
  session: SessionConfig;
  setSession: (next: SessionConfig) => void;
  updateField: <K extends keyof SessionConfig>(key: K, value: SessionConfig[K]) => void;
  canWrite: boolean;
  canApprove: boolean;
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

  const canWrite = session.actorRole !== "auditor_viewer";
  const canApprove =
    session.actorRole === "reviewer" || session.actorRole === "system_admin";

  return (
    <SessionContext.Provider
      value={{ session, setSession, updateField, canWrite, canApprove }}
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

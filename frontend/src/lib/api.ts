import type {
  AgentDraftItem,
  AuditLogItem,
  CaseItem,
  DocumentItem,
  EmbeddingItem,
  EntityItem,
  GraphTraverseResponse,
  HealthDbResponse,
  KycInvestigateResponse,
  MeResponse,
  PaginatedResponse,
  RelationshipItem,
  SearchResponse,
  SessionConfig,
  TokenResponse,
} from "./types";

const API_BASE = (
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/$/, "");

export class ApiError extends Error {
  status: number;
  code: string;

  constructor(status: number, code: string, detail: string) {
    super(detail);
    this.status = status;
    this.code = code;
  }
}

async function request<T>(
  path: string,
  options: {
    method?: string;
    session?: SessionConfig;
    body?: unknown;
    params?: Record<string, string | number | undefined | null>;
  } = {}
): Promise<T> {
  const url = new URL(`${API_BASE}${path}`);
  if (options.params) {
    for (const [key, value] of Object.entries(options.params)) {
      if (value !== undefined && value !== null && value !== "") {
        url.searchParams.set(key, String(value));
      }
    }
  }

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };
  if (options.session) {
    if (options.session.authMode === "jwt" && options.session.accessToken) {
      headers["Authorization"] = `Bearer ${options.session.accessToken}`;
    } else {
      headers["X-Tenant-Id"] = options.session.tenantId;
      headers["X-Actor-Id"] = options.session.actorId;
      headers["X-Actor-Role"] = options.session.actorRole;
    }
  }

  let response: Response;
  try {
    response = await fetch(url.toString(), {
      method: options.method || "GET",
      headers,
      body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
      cache: "no-store",
    });
  } catch {
    throw new ApiError(503, "network_error", `Cannot reach API at ${API_BASE}`);
  }

  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail =
      typeof payload?.detail === "string"
        ? payload.detail
        : `HTTP ${response.status}`;
    const code = typeof payload?.code === "string" ? payload.code : "http_error";
    throw new ApiError(response.status, code, detail);
  }
  return payload as T;
}

export const api = {
  baseUrl: API_BASE,

  healthDb(): Promise<HealthDbResponse> {
    return request<HealthDbResponse>("/health/db");
  },

  login(body: {
    tenant_id: string;
    email: string;
    password: string;
  }): Promise<TokenResponse> {
    return request<TokenResponse>("/api/v1/auth/login", { method: "POST", body });
  },

  refresh(body: { tenant_id: string; refresh_token: string }): Promise<TokenResponse> {
    return request<TokenResponse>("/api/v1/auth/refresh", { method: "POST", body });
  },

  logout(session: SessionConfig, refreshToken: string): Promise<{ revoked: boolean }> {
    return request("/api/v1/auth/logout", {
      method: "POST",
      session,
      body: { refresh_token: refreshToken },
    });
  },

  me(session: SessionConfig): Promise<MeResponse> {
    return request<MeResponse>("/api/v1/auth/me", { session });
  },

  listEntities(
    session: SessionConfig,
    params?: {
      entity_type?: string;
      risk_level?: number;
      status?: string;
      attributes_filter?: string;
      limit?: number;
      offset?: number;
    }
  ): Promise<PaginatedResponse<EntityItem>> {
    return request("/api/v1/entities", { session, params });
  },

  createEntity(
    session: SessionConfig,
    body: {
      entity_type: string;
      canonical_name: string;
      risk_level: number;
      classification_level: number;
      attributes: Record<string, unknown>;
    }
  ): Promise<EntityItem> {
    return request("/api/v1/entities", { method: "POST", session, body });
  },

  deleteEntity(session: SessionConfig, entityId: string): Promise<EntityItem> {
    return request(`/api/v1/entities/${entityId}`, { method: "DELETE", session });
  },

  createRelationship(
    session: SessionConfig,
    body: {
      source_entity_id: string;
      target_entity_id: string;
      relation_type: string;
      risk_level: number;
      weight?: string;
    }
  ): Promise<RelationshipItem> {
    return request("/api/v1/relationships", { method: "POST", session, body });
  },

  listCases(
    session: SessionConfig,
    params?: { status?: string; priority?: number; limit?: number; offset?: number }
  ): Promise<PaginatedResponse<CaseItem>> {
    return request("/api/v1/cases", { session, params });
  },

  createCase(
    session: SessionConfig,
    body: {
      case_code: string;
      title: string;
      description: string;
      priority: number;
    }
  ): Promise<CaseItem> {
    return request("/api/v1/cases", { method: "POST", session, body });
  },

  updateCase(
    session: SessionConfig,
    caseId: string,
    body: { status?: string; priority?: number; title?: string }
  ): Promise<CaseItem> {
    return request(`/api/v1/cases/${caseId}`, { method: "PATCH", session, body });
  },

  linkEntityToCase(
    session: SessionConfig,
    caseId: string,
    body: { entity_id: string; role_in_case: string }
  ): Promise<unknown> {
    return request(`/api/v1/cases/${caseId}/entities`, {
      method: "POST",
      session,
      body,
    });
  },

  unlinkEntityFromCase(
    session: SessionConfig,
    caseId: string,
    entityId: string
  ): Promise<unknown> {
    return request(`/api/v1/cases/${caseId}/entities/${entityId}`, {
      method: "DELETE",
      session,
    });
  },

  listDocuments(
    session: SessionConfig,
    params?: { language?: string; limit?: number; offset?: number }
  ): Promise<PaginatedResponse<DocumentItem>> {
    return request("/api/v1/documents", { session, params });
  },

  ingestDocument(
    session: SessionConfig,
    body: {
      title: string;
      language: "spanish" | "english";
      content: string;
      classification_level: number;
    }
  ): Promise<DocumentItem> {
    return request("/api/v1/documents", { method: "POST", session, body });
  },

  generateEmbedding(
    session: SessionConfig,
    documentId: string,
    chunkIndex = 0
  ): Promise<EmbeddingItem> {
    return request(`/api/v1/documents/${documentId}/embeddings`, {
      method: "POST",
      session,
      body: { chunk_index: chunkIndex },
    });
  },

  traverseGraph(
    session: SessionConfig,
    body: {
      root_entity_id: string;
      max_depth: number;
      max_nodes: number;
      direction: "outbound" | "inbound" | "both";
      rel_types?: string[];
      risk_levels?: number[];
    }
  ): Promise<GraphTraverseResponse> {
    return request("/api/v1/graph/traverse", { method: "POST", session, body });
  },

  searchFts(
    session: SessionConfig,
    body: { query: string; lang: "spanish" | "english" | "both"; limit: number }
  ): Promise<SearchResponse> {
    return request("/api/v1/search/fts", { method: "POST", session, body });
  },

  searchSemantic(
    session: SessionConfig,
    body: {
      query: string;
      lang: "spanish" | "english" | "both";
      ef_search: number;
      limit: number;
    }
  ): Promise<SearchResponse> {
    return request("/api/v1/search/semantic", { method: "POST", session, body });
  },

  searchHybrid(
    session: SessionConfig,
    body: {
      query: string;
      lang: "spanish" | "english" | "both";
      ef_search: number;
      rrf_k: number;
      limit: number;
    }
  ): Promise<SearchResponse> {
    return request("/api/v1/search/hybrid", { method: "POST", session, body });
  },

  investigateKyc(
    session: SessionConfig,
    body: {
      entity_id: string;
      case_id?: string | null;
      query?: string;
      max_depth: number;
      draft_type: "risk_summary" | "case_note" | "relationship" | "entity";
    }
  ): Promise<KycInvestigateResponse> {
    return request("/api/v1/agents/kyc/investigate", {
      method: "POST",
      session,
      body,
    });
  },

  listAgentDrafts(
    session: SessionConfig,
    params?: { status?: string; draft_type?: string; limit?: number; offset?: number }
  ): Promise<PaginatedResponse<AgentDraftItem>> {
    return request("/api/v1/agent-drafts", { session, params });
  },

  approveDraft(
    session: SessionConfig,
    draftId: string,
    body: { apply_changes: boolean; review_note?: string }
  ): Promise<AgentDraftItem> {
    return request(`/api/v1/agent-drafts/${draftId}/approve`, {
      method: "POST",
      session,
      body,
    });
  },

  rejectDraft(
    session: SessionConfig,
    draftId: string,
    body: { reason: string }
  ): Promise<AgentDraftItem> {
    return request(`/api/v1/agent-drafts/${draftId}/reject`, {
      method: "POST",
      session,
      body,
    });
  },

  listAuditLogs(
    session: SessionConfig,
    params?: {
      actor_id?: string;
      action?: string;
      entity_id?: string;
      limit?: number;
      offset?: number;
    }
  ): Promise<PaginatedResponse<AuditLogItem>> {
    return request("/api/v1/audit-logs", { session, params });
  },
};

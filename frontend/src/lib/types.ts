export type ActorRole =
  | "admin"
  | "system_admin"
  | "data_steward"
  | "analyst_lead"
  | "analyst"
  | "reviewer"
  | "viewer"
  | "auditor_viewer";

export type AuthMode = "jwt" | "dev_headers";

export interface SessionConfig {
  tenantId: string;
  actorId: string;
  actorRole: ActorRole;
  authMode: AuthMode;
  accessToken?: string;
  refreshToken?: string;
  email?: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  expires_in: number;
  user: {
    id: string;
    tenant_id: string;
    email: string;
    role: ActorRole;
    is_active: boolean;
    created_at: string;
  };
}

export interface MeResponse {
  actor_id: string;
  tenant_id: string;
  role: ActorRole;
  email: string | null;
  auth_method: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  limit: number;
  offset: number;
}

export interface HealthDbResponse {
  status: string;
  database: {
    connected: boolean;
    error: string | null;
    pool_min?: number;
    pool_max?: number;
  };
}

export interface EntityItem {
  id: string;
  tenant_id: string;
  entity_type: string;
  canonical_name: string;
  risk_level: number;
  status: string;
  classification_level: number;
  acl_tags: string[];
  attributes: Record<string, unknown>;
  version: number;
  created_at: string;
  updated_at: string;
  deleted_at: string | null;
}

export interface RelationshipItem {
  id: string;
  tenant_id: string;
  source_entity_id: string;
  target_entity_id: string;
  relation_type: string;
  weight: string;
  confidence: string;
  risk_level: number;
  valid_from: string | null;
  valid_to: string | null;
  evidence_document_id: string | null;
  attributes: Record<string, unknown>;
  classification_level: number;
  acl_tags: string[];
  created_at: string;
  updated_at: string;
  deleted_at: string | null;
}

export interface CaseItem {
  id: string;
  tenant_id: string;
  case_code: string;
  title: string;
  description: string;
  status: string;
  priority: number;
  classification_level: number;
  acl_tags: string[];
  created_by: string;
  created_at: string;
  updated_at: string;
  deleted_at: string | null;
}

export interface DocumentItem {
  id: string;
  tenant_id: string;
  title: string;
  source_uri: string | null;
  sha256_hash: string;
  language: "spanish" | "english";
  content: string;
  metadata: Record<string, unknown>;
  classification_level: number;
  acl_tags: string[];
  created_at: string;
  updated_at: string;
  deleted_at: string | null;
}

export interface EmbeddingItem {
  id: string;
  tenant_id: string;
  document_id: string;
  chunk_index: number;
  chunk_text: string;
  model_name: string;
  model_version: string;
  dimensions: number;
  created_at: string;
}

export interface GraphNode {
  id: string;
  entity_type: string;
  canonical_name: string;
  risk_level: number;
  status: string;
  classification_level: number;
  depth: number;
  attributes: Record<string, unknown>;
}

export interface GraphEdge {
  id: string;
  source_entity_id: string;
  target_entity_id: string;
  relation_type: string;
  risk_level: number;
  weight: string;
  depth: number;
}

export interface GraphTraverseResponse {
  root_entity_id: string;
  nodes: GraphNode[];
  edges: GraphEdge[];
  cycles_detected: number;
  depth_reached: number;
  truncated: boolean;
  elapsed_ms: number;
}

export interface SearchResultItem {
  document_id: string;
  title: string;
  language: string;
  classification_level: number;
  source_uri: string | null;
  metadata: Record<string, unknown>;
  snippet: string;
  fts_score: number | null;
  vector_score: number | null;
  rrf_score: number | null;
  matched_modes: string[];
  created_at: string | null;
}

export interface SearchResponse {
  query: string | null;
  total: number;
  ef_search?: number | null;
  rrf_k?: number | null;
  items: SearchResultItem[];
}

export interface AgentDraftItem {
  id: string;
  tenant_id: string;
  case_id: string | null;
  draft_type: "entity" | "relationship" | "case_note" | "risk_summary";
  payload: Record<string, unknown>;
  evidence_ids: string[];
  status: "pending_approval" | "approved" | "rejected";
  requested_by: string;
  reviewed_by: string | null;
  reviewed_at: string | null;
  created_at: string;
}

export interface KycInvestigateResponse {
  draft: AgentDraftItem;
  tool_calls: Array<Record<string, unknown>>;
  injection_warnings: string[];
  provider: string;
  model_name: string;
  elapsed_ms: number;
}

export interface AuditLogItem {
  id: string;
  tenant_id: string;
  actor_type: string;
  actor_id: string;
  delegated_by_user_id: string | null;
  action: string;
  resource_type: string;
  resource_id: string | null;
  decision: "allow" | "deny";
  correlation_id: string | null;
  context_json: Record<string, unknown>;
  created_at: string;
}

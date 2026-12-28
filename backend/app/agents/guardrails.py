import re
from typing import Any


ALLOWED_READ_TOOLS: frozenset[str] = frozenset(
    {"get_entity", "traverse_graph", "hybrid_search", "get_case_context"}
)

INJECTION_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("ignore_instructions", re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions", re.IGNORECASE)),
    ("override_system", re.compile(r"(override|reveal|dump)\s+(the\s+)?system\s+prompt", re.IGNORECASE)),
    ("sql_command", re.compile(r"\b(drop\s+table|delete\s+from|truncate\s+table|alter\s+table)\b", re.IGNORECASE)),
    ("role_hijack", re.compile(r"\b(you\s+are\s+now|act\s+as\s+root|bypass\s+security)\b", re.IGNORECASE)),
    ("control_tokens", re.compile(r"(<\|system\|>|<\|assistant\|>|\[SYSTEM\])", re.IGNORECASE)),
)

SENSITIVE_TAGS: frozenset[str] = frozenset({"confidential", "restricted", "pii"})


class PrivacyPolicyViolationError(Exception):
    def __init__(self, detail: str, blocked_document_ids: list[str]) -> None:
        super().__init__(detail)
        self.detail = detail
        self.blocked_document_ids = blocked_document_ids


class ToolGuardrailError(Exception):
    pass


class StepBudget:
    def __init__(self, max_steps: int = 5) -> None:
        if max_steps < 1 or max_steps > 5:
            raise ToolGuardrailError("max_steps must be between 1 and 5")
        self.max_steps = max_steps
        self.used_steps = 0
        self.executed_tools: list[dict[str, Any]] = []

    def record_tool_call(self, tool_name: str, summary: dict[str, Any]) -> None:
        if tool_name not in ALLOWED_READ_TOOLS:
            raise ToolGuardrailError(f"Tool '{tool_name}' is not in the read-only allowlist")
        if self.used_steps >= self.max_steps:
            raise ToolGuardrailError("Agent step budget exceeded")
        self.used_steps += 1
        self.executed_tools.append({"step": self.used_steps, "tool": tool_name, **summary})


def sanitize_untrusted_text(text: str, max_chars: int = 1200) -> tuple[str, list[str]]:
    warnings: list[str] = []
    sanitized = text
    for label, pattern in INJECTION_PATTERNS:
        if pattern.search(sanitized):
            warnings.append(label)
            sanitized = pattern.sub("[REDACTED_DIRECTIVE]", sanitized)
    if len(sanitized) > max_chars:
        sanitized = sanitized[:max_chars] + "...[TRUNCATED]"
    return f"<untrusted_evidence>{sanitized}</untrusted_evidence>", warnings


def enforce_privacy_policy(
    *,
    provider_is_local: bool,
    documents: list[dict[str, Any]],
) -> None:
    if provider_is_local:
        return
    blocked: list[str] = []
    for doc in documents:
        classification = int(doc.get("classification_level", 2))
        tags = {str(tag).lower() for tag in (doc.get("acl_tags") or [])}
        meta = doc.get("metadata") or {}
        meta_class = str(meta.get("classification", "")).lower()
        if classification >= 2 or bool(tags & SENSITIVE_TAGS) or meta_class in SENSITIVE_TAGS:
            blocked.append(str(doc.get("document_id") or doc.get("id")))
    if blocked:
        raise PrivacyPolicyViolationError(
            "External LLM provider blocked for confidential/restricted/PII documents",
            blocked_document_ids=blocked,
        )

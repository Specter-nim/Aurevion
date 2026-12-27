from datetime import datetime
from enum import Enum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class SearchLanguage(str, Enum):
    SPANISH = "spanish"
    ENGLISH = "english"
    BOTH = "both"


class FtsSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=1000)
    lang: SearchLanguage = SearchLanguage.BOTH
    classification_level: int | None = Field(default=None, ge=0, le=3)
    entity_id: UUID | None = None
    limit: int = Field(default=10, ge=1, le=100)


class SemanticSearchRequest(BaseModel):
    query: str | None = Field(default=None, min_length=1, max_length=2000)
    query_vector: list[float] | None = None
    lang: SearchLanguage = SearchLanguage.BOTH
    classification_level: int | None = Field(default=None, ge=0, le=3)
    entity_id: UUID | None = None
    model_name: str | None = None
    ef_search: int = Field(default=80, ge=40, le=120)
    limit: int = Field(default=10, ge=1, le=100)

    @model_validator(mode="after")
    def validate_query_source(self) -> "SemanticSearchRequest":
        if self.query is None and self.query_vector is None:
            raise ValueError("Either query or query_vector must be provided")
        if self.query_vector is not None and len(self.query_vector) != 768:
            raise ValueError("query_vector must contain exactly 768 dimensions")
        return self


class HybridSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=2000)
    query_vector: list[float] | None = None
    lang: SearchLanguage = SearchLanguage.BOTH
    classification_level: int | None = Field(default=None, ge=0, le=3)
    entity_id: UUID | None = None
    model_name: str | None = None
    ef_search: int = Field(default=80, ge=40, le=120)
    rrf_k: int = Field(default=60, ge=1, le=1000)
    fts_weight: float = Field(default=1.0, ge=0.0, le=10.0)
    semantic_weight: float = Field(default=1.0, ge=0.0, le=10.0)
    limit: int = Field(default=10, ge=1, le=100)

    @model_validator(mode="after")
    def validate_hybrid_vector(self) -> "HybridSearchRequest":
        if self.query_vector is not None and len(self.query_vector) != 768:
            raise ValueError("query_vector must contain exactly 768 dimensions")
        return self


class SearchResultItem(BaseModel):
    document_id: UUID
    title: str
    language: str
    classification_level: int
    source_uri: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)
    snippet: str = ""
    fts_score: float | None = None
    vector_score: float | None = None
    rrf_score: float | None = None
    matched_modes: list[str]
    created_at: datetime | None = None


class SearchResponse(BaseModel):
    query: str | None = None
    total: int = Field(ge=0)
    ef_search: int | None = None
    rrf_k: int | None = None
    items: list[SearchResultItem]

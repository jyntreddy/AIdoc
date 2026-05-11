"""RAG (Retrieval-Augmented Generation) schemas."""

from datetime import datetime
from typing import Optional, Dict, Any, List
from uuid import UUID
from pydantic import BaseModel, Field


class ChunkResponse(BaseModel):
    """Text chunk response."""
    id: UUID
    document_id: UUID
    chunk_index: int
    content: str
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ChatMessageInput(BaseModel):
    """Input schema for chat messages."""
    content: str = Field(..., min_length=1, max_length=4000)
    session_id: Optional[UUID] = None


class ChatMessageResponse(BaseModel):
    """Chat message response."""
    id: UUID
    session_id: UUID
    role: str
    content: str
    retrieved_chunks: Optional[List[Dict[str, Any]]] = None
    sources: Optional[List[Dict[str, Any]]] = None
    metadata: Optional[Dict[str, Any]] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ChatSessionResponse(BaseModel):
    """Chat session response."""
    id: UUID
    user_id: UUID
    title: Optional[str]
    is_active: bool
    messages: List[ChatMessageResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RAGQuery(BaseModel):
    """RAG query input."""
    query: str = Field(..., min_length=1, max_length=1000)
    top_k: int = Field(default=5, ge=1, le=20)
    filter: Optional[Dict[str, Any]] = None
    session_id: Optional[UUID] = None
    include_sources: bool = True


class RAGResponse(BaseModel):
    """RAG query response."""
    answer: str
    sources: List[Dict[str, Any]] = Field(default_factory=list)
    retrieved_chunks: List[Dict[str, Any]] = Field(default_factory=list)
    confidence: Optional[float] = None
    metadata: Optional[Dict[str, Any]] = None


class SemanticSearchRequest(BaseModel):
    """Semantic search request."""
    query: str = Field(..., min_length=1, max_length=500)
    top_k: int = Field(default=10, ge=1, le=50)
    filter: Optional[Dict[str, Any]] = None
    threshold: Optional[float] = Field(default=None, ge=0.0, le=1.0)


class SemanticSearchResult(BaseModel):
    """Individual search result."""
    chunk_id: UUID
    document_id: UUID
    content: str
    score: float
    metadata: Optional[Dict[str, Any]] = None


class SemanticSearchResponse(BaseModel):
    """Semantic search response."""
    results: List[SemanticSearchResult]
    total_results: int
    query: str

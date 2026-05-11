"""Pydantic schemas for API validation."""

from .user import (
    UserBase,
    UserCreate,
    UserUpdate,
    UserInDB,
    UserResponse,
    Token,
    TokenPayload,
)
from .document import (
    DocumentBase,
    DocumentCreate,
    DocumentUpdate,
    DocumentResponse,
    DocumentListResponse,
    DocumentStatus,
    DocumentType,
)
from .email import (
    EmailBase,
    EmailCreate,
    EmailResponse,
    EmailWithAttachments,
)
from .rag import (
    ChatMessageInput,
    ChatMessageResponse,
    ChatSessionResponse,
    RAGQuery,
    RAGResponse,
    ChunkResponse,
)
from .feedback import (
    FeedbackCreate,
    FeedbackResponse,
)

__all__ = [
    # User schemas
    "UserBase",
    "UserCreate",
    "UserUpdate",
    "UserInDB",
    "UserResponse",
    "Token",
    "TokenPayload",
    # Document schemas
    "DocumentBase",
    "DocumentCreate",
    "DocumentUpdate",
    "DocumentResponse",
    "DocumentListResponse",
    "DocumentStatus",
    "DocumentType",
    # Email schemas
    "EmailBase",
    "EmailCreate",
    "EmailResponse",
    "EmailWithAttachments",
    # RAG schemas
    "ChatMessageInput",
    "ChatMessageResponse",
    "ChatSessionResponse",
    "RAGQuery",
    "RAGResponse",
    "ChunkResponse",
    # Feedback schemas
    "FeedbackCreate",
    "FeedbackResponse",
]

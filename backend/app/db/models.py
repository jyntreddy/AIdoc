"""SQLAlchemy database models."""

from datetime import datetime
from typing import Optional
from sqlalchemy import (
    String,
    Integer,
    Boolean,
    DateTime,
    Text,
    JSON,
    ForeignKey,
    Enum as SQLEnum,
    Index,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
import enum

from .base import Base


class DocumentStatus(str, enum.Enum):
    """Document processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class DocumentType(str, enum.Enum):
    """Document type classification."""
    PDF = "pdf"
    IMAGE = "image"
    EMAIL = "email"
    TEXT = "text"
    WORD = "word"
    EXCEL = "excel"
    OTHER = "other"


class ProcessingStage(str, enum.Enum):
    """Processing pipeline stages."""
    DOWNLOAD = "download"
    OCR = "ocr"
    EXTRACTION = "extraction"
    CLASSIFICATION = "classification"
    EMBEDDING = "embedding"
    INDEXING = "indexing"


class User(Base):
    """User model for authentication."""
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[Optional[str]] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    role: Mapped[str] = mapped_column(String(50), default="user", nullable=False)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )
    
    # Relationships
    documents: Mapped[list["Document"]] = relationship(back_populates="owner", cascade="all, delete-orphan")
    chat_sessions: Mapped[list["ChatSession"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    feedbacks: Mapped[list["Feedback"]] = relationship(back_populates="user", cascade="all, delete-orphan")


class Document(Base):
    """Document model for processed files."""
    __tablename__ = "documents"
    __table_args__ = (
        Index('ix_documents_owner_status', 'owner_id', 'status'),
        Index('ix_documents_type_status', 'document_type', 'status'),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(512), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    
    document_type: Mapped[DocumentType] = mapped_column(
        SQLEnum(DocumentType),
        default=DocumentType.OTHER,
        nullable=False
    )
    status: Mapped[DocumentStatus] = mapped_column(
        SQLEnum(DocumentStatus),
        default=DocumentStatus.PENDING,
        nullable=False,
        index=True
    )
    
    # Content
    extracted_text: Mapped[Optional[str]] = mapped_column(Text)
    ocr_text: Mapped[Optional[str]] = mapped_column(Text)
    
    # Metadata
    metadata: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    classification: Mapped[Optional[dict]] = mapped_column(JSONB)
    
    # Processing
    processing_started_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    processing_completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    error_message: Mapped[Optional[str]] = mapped_column(Text)
    
    # Relationships
    owner_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    owner: Mapped["User"] = relationship(back_populates="documents")
    
    chunks: Mapped[list["Chunk"]] = relationship(back_populates="document", cascade="all, delete-orphan")
    email: Mapped[Optional["Email"]] = relationship(back_populates="document", uselist=False)
    processing_jobs: Mapped[list["ProcessingJob"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan"
    )
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )


class Email(Base):
    """Email-specific metadata."""
    __tablename__ = "emails"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    document_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("documents.id"),
        unique=True,
        nullable=False
    )
    
    message_id: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    subject: Mapped[Optional[str]] = mapped_column(String(500))
    sender: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    recipients: Mapped[list] = mapped_column(JSONB, default=list)
    cc: Mapped[Optional[list]] = mapped_column(JSONB)
    bcc: Mapped[Optional[list]] = mapped_column(JSONB)
    
    email_date: Mapped[Optional[datetime]] = mapped_column(DateTime, index=True)
    has_attachments: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    attachment_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    
    # Raw email data
    raw_headers: Mapped[Optional[dict]] = mapped_column(JSONB)
    body_html: Mapped[Optional[str]] = mapped_column(Text)
    body_text: Mapped[Optional[str]] = mapped_column(Text)
    
    # Relationships
    document: Mapped["Document"] = relationship(back_populates="email")
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class Chunk(Base):
    """Text chunks for RAG."""
    __tablename__ = "chunks"
    __table_args__ = (
        Index('ix_chunks_document_index', 'document_id', 'chunk_index'),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    document_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("documents.id"),
        nullable=False,
        index=True
    )
    
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    
    # Embedding metadata
    vector_id: Mapped[Optional[str]] = mapped_column(String(255))  # ChromaDB ID
    embedding_model: Mapped[Optional[str]] = mapped_column(String(100))
    
    # Context
    metadata: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    
    # Relationships
    document: Mapped["Document"] = relationship(back_populates="chunks")
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class ChatSession(Base):
    """Chat session for RAG conversations."""
    __tablename__ = "chat_sessions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )
    
    title: Mapped[Optional[str]] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    
    # Session metadata
    metadata: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    
    # Relationships
    user: Mapped["User"] = relationship(back_populates="chat_sessions")
    messages: Mapped[list["ChatMessage"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="ChatMessage.created_at"
    )
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )


class ChatMessage(Base):
    """Individual chat messages."""
    __tablename__ = "chat_messages"
    __table_args__ = (
        Index('ix_chat_messages_session_created', 'session_id', 'created_at'),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    session_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("chat_sessions.id"),
        nullable=False,
        index=True
    )
    
    role: Mapped[str] = mapped_column(String(50), nullable=False)  # user, assistant, system
    content: Mapped[str] = mapped_column(Text, nullable=False)
    
    # RAG context
    retrieved_chunks: Mapped[Optional[list]] = mapped_column(JSONB)
    sources: Mapped[Optional[list]] = mapped_column(JSONB)
    
    # Metadata
    metadata: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    
    # Relationships
    session: Mapped["ChatSession"] = relationship(back_populates="messages")
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class Feedback(Base):
    """Human feedback for model improvement."""
    __tablename__ = "feedbacks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )
    
    # What was evaluated
    entity_type: Mapped[str] = mapped_column(String(50), nullable=False)  # classification, chat, extraction
    entity_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), nullable=False, index=True)
    
    # Feedback
    rating: Mapped[Optional[int]] = mapped_column(Integer)  # 1-5 scale
    is_correct: Mapped[Optional[bool]] = mapped_column(Boolean)
    corrected_value: Mapped[Optional[dict]] = mapped_column(JSONB)
    comment: Mapped[Optional[str]] = mapped_column(Text)
    
    # Context
    original_value: Mapped[Optional[dict]] = mapped_column(JSONB)
    metadata: Mapped[Optional[dict]] = mapped_column(JSONB, default=dict)
    
    # Relationships
    user: Mapped["User"] = relationship(back_populates="feedbacks")
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class ProcessingJob(Base):
    """Track document processing jobs."""
    __tablename__ = "processing_jobs"
    __table_args__ = (
        Index('ix_processing_jobs_status_stage', 'status', 'stage'),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    document_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("documents.id"),
        nullable=False,
        index=True
    )
    
    stage: Mapped[ProcessingStage] = mapped_column(
        SQLEnum(ProcessingStage),
        nullable=False
    )
    status: Mapped[DocumentStatus] = mapped_column(
        SQLEnum(DocumentStatus),
        default=DocumentStatus.PENDING,
        nullable=False
    )
    
    # Celery task
    celery_task_id: Mapped[Optional[str]] = mapped_column(String(255), unique=True, index=True)
    
    # Progress
    progress_percent: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    message: Mapped[Optional[str]] = mapped_column(String(500))
    error_message: Mapped[Optional[str]] = mapped_column(Text)
    
    # Timing
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    
    # Results
    result: Mapped[Optional[dict]] = mapped_column(JSONB)
    
    # Relationships
    document: Mapped["Document"] = relationship(back_populates="processing_jobs")
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )

"""Document schemas."""

from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field
from enum import Enum


class DocumentStatus(str, Enum):
    """Document processing status."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class DocumentType(str, Enum):
    """Document type classification."""
    PDF = "pdf"
    IMAGE = "image"
    EMAIL = "email"
    TEXT = "text"
    WORD = "word"
    EXCEL = "excel"
    OTHER = "other"


class DocumentBase(BaseModel):
    """Base document schema."""
    filename: str
    document_type: Optional[DocumentType] = DocumentType.OTHER
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class DocumentCreate(DocumentBase):
    """Schema for creating a document."""
    file_path: str
    file_size: int
    mime_type: str
    original_filename: str


class DocumentUpdate(BaseModel):
    """Schema for updating a document."""
    status: Optional[DocumentStatus] = None
    extracted_text: Optional[str] = None
    ocr_text: Optional[str] = None
    classification: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None


class DocumentResponse(BaseModel):
    """Document schema for API responses."""
    id: UUID
    filename: str
    original_filename: str
    file_size: int
    mime_type: str
    document_type: DocumentType
    status: DocumentStatus
    extracted_text: Optional[str] = None
    ocr_text: Optional[str] = None
    classification: Optional[Dict[str, Any]] = None
    metadata: Optional[Dict[str, Any]] = None
    processing_started_at: Optional[datetime] = None
    processing_completed_at: Optional[datetime] = None
    error_message: Optional[str] = None
    owner_id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """Paginated document list response."""
    items: list[DocumentResponse]
    total: int
    page: int
    page_size: int
    pages: int


class DocumentClassification(BaseModel):
    """Document classification result."""
    document_type: str
    confidence: float
    category: Optional[str] = None
    subcategory: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    entities: Optional[Dict[str, Any]] = None
    sentiment: Optional[str] = None


class ProcessingJobResponse(BaseModel):
    """Processing job status response."""
    id: UUID
    document_id: UUID
    stage: str
    status: DocumentStatus
    progress_percent: int
    message: Optional[str] = None
    error_message: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True

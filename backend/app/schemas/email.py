"""Email schemas."""

from datetime import datetime
from typing import Optional, Dict, Any, List
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field


class EmailBase(BaseModel):
    """Base email schema."""
    subject: Optional[str] = None
    sender: EmailStr
    recipients: List[EmailStr] = Field(default_factory=list)
    cc: Optional[List[EmailStr]] = None
    bcc: Optional[List[EmailStr]] = None


class EmailCreate(EmailBase):
    """Schema for creating an email."""
    message_id: str
    email_date: Optional[datetime] = None
    body_html: Optional[str] = None
    body_text: Optional[str] = None
    raw_headers: Optional[Dict[str, Any]] = None
    has_attachments: bool = False
    attachment_count: int = 0


class EmailResponse(BaseModel):
    """Email schema for API responses."""
    id: UUID
    document_id: UUID
    message_id: str
    subject: Optional[str]
    sender: str
    recipients: List[str]
    cc: Optional[List[str]] = None
    email_date: Optional[datetime]
    has_attachments: bool
    attachment_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class EmailWithAttachments(EmailResponse):
    """Email with full content and attachments."""
    body_html: Optional[str] = None
    body_text: Optional[str] = None
    raw_headers: Optional[Dict[str, Any]] = None
    attachments: List[Dict[str, Any]] = Field(default_factory=list)


class EmailSyncRequest(BaseModel):
    """Request to sync emails from IMAP."""
    folder: str = "INBOX"
    limit: Optional[int] = Field(default=100, le=1000)
    since_date: Optional[datetime] = None
    unseen_only: bool = True


class EmailSyncResponse(BaseModel):
    """Response from email sync operation."""
    total_fetched: int
    total_processed: int
    total_failed: int
    emails: List[EmailResponse] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)

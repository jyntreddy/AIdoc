"""Chat session and message schemas."""

from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field


class ChatSessionCreate(BaseModel):
    """Create chat session request."""
    title: Optional[str] = Field(None, description="Session title")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class ChatSessionResponse(BaseModel):
    """Chat session response."""
    id: UUID
    user_id: UUID
    title: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class ChatMessageResponse(BaseModel):
    """Chat message response."""
    id: UUID
    session_id: UUID
    role: str
    content: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime
    
    model_config = {"from_attributes": True}

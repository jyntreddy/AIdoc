"""Feedback schemas for human-in-the-loop."""

from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID
from pydantic import BaseModel, Field


class FeedbackCreate(BaseModel):
    """Schema for creating feedback."""
    entity_type: str = Field(..., description="Type of entity (classification, chat, extraction)")
    entity_id: UUID = Field(..., description="ID of the entity being rated")
    rating: Optional[int] = Field(None, ge=1, le=5, description="Rating from 1-5")
    is_correct: Optional[bool] = Field(None, description="Whether the result was correct")
    corrected_value: Optional[Dict[str, Any]] = Field(None, description="Corrected value if incorrect")
    comment: Optional[str] = Field(None, max_length=1000, description="Optional comment")
    original_value: Optional[Dict[str, Any]] = Field(None, description="Original value for comparison")
    metadata: Optional[Dict[str, Any]] = Field(default_factory=dict)


class FeedbackResponse(BaseModel):
    """Feedback response schema."""
    id: UUID
    user_id: UUID
    entity_type: str
    entity_id: UUID
    rating: Optional[int]
    is_correct: Optional[bool]
    corrected_value: Optional[Dict[str, Any]]
    comment: Optional[str]
    original_value: Optional[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]]
    created_at: datetime

    class Config:
        from_attributes = True


class FeedbackStats(BaseModel):
    """Feedback statistics."""
    total_feedback: int
    average_rating: Optional[float]
    correct_count: int
    incorrect_count: int
    by_entity_type: Dict[str, int]

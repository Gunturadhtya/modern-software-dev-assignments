"""Pydantic models for request/response validation and API documentation."""

from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel, Field


# --- Notes ---


class NoteCreate(BaseModel):
    """Request model for creating a note."""

    content: str = Field(..., min_length=1, description="The content of the note")


class NoteResponse(BaseModel):
    """Response model for a note."""

    id: int
    content: str
    created_at: str


# --- Action Items ---


class ActionItemResponse(BaseModel):
    """Response model for an action item."""

    id: int
    note_id: Optional[int] = None
    text: str
    done: bool
    created_at: str


class ExtractRequest(BaseModel):
    """Request model for extracting action items."""

    text: str = Field(..., min_length=1, description="Text to extract action items from")
    save_note: Optional[bool] = Field(
        False, description="Whether to save the text as a note"
    )


class ExtractResponse(BaseModel):
    """Response model for action item extraction."""

    note_id: Optional[int] = None
    items: List[ActionItemResponse]


class ActionItemUpdate(BaseModel):
    """Request model for updating an action item."""

    done: bool = Field(..., description="Whether the action item is done")

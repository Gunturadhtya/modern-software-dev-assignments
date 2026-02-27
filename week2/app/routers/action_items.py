from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, HTTPException

from .. import db
from ..schemas import (
    ActionItemResponse,
    ActionItemUpdate,
    ExtractRequest,
    ExtractResponse,
)
from ..services.extract import extract_action_items, extract_action_items_llm


router = APIRouter(prefix="/action-items", tags=["action-items"])


@router.post("/extract", response_model=ExtractResponse, status_code=201)
def extract(payload: ExtractRequest) -> ExtractResponse:
    """Extract action items from text."""
    try:
        note_id: Optional[int] = None
        if payload.save_note:
            note_id = db.insert_note(payload.text)

        items = extract_action_items(payload.text)
        ids = db.insert_action_items(items, note_id=note_id)

        # Fetch created rows to include metadata in response
        rows = db.list_action_items(note_id=note_id)
        inserted = [r for r in rows if r["id"] in ids]

        return ExtractResponse(
            note_id=note_id, items=[ActionItemResponse(**r) for r in inserted]
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Failed to extract action items: {str(exc)}"
        )


@router.post("/extract/llm", response_model=ExtractResponse, status_code=201)
def extract_llm(payload: ExtractRequest) -> ExtractResponse:
    """Extract action items from text using LLM (via Ollama)."""
    try:
        note_id: Optional[int] = None
        if payload.save_note:
            note_id = db.insert_note(payload.text)

        items = extract_action_items_llm(payload.text)
        ids = db.insert_action_items(items, note_id=note_id)

        # Fetch created rows to include metadata in response
        rows = db.list_action_items(note_id=note_id)
        inserted = [r for r in rows if r["id"] in ids]

        return ExtractResponse(
            note_id=note_id, items=[ActionItemResponse(**r) for r in inserted]
        )
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Failed to extract action items with LLM: {str(exc)}"
        )


@router.get("", response_model=List[ActionItemResponse])
def list_all(note_id: Optional[int] = None) -> List[ActionItemResponse]:
    """List action items, optionally filtered by note_id."""
    try:
        rows = db.list_action_items(note_id=note_id)
        return [ActionItemResponse(**r) for r in rows]
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Failed to list action items: {str(exc)}"
        )


@router.put("/{action_item_id}", response_model=ActionItemResponse)
def mark_done(action_item_id: int, payload: ActionItemUpdate) -> ActionItemResponse:
    """Mark an action item as done or not done."""
    try:
        # Verify the action item exists
        rows = db.list_action_items()
        item = next((r for r in rows if r["id"] == action_item_id), None)
        if item is None:
            raise HTTPException(status_code=404, detail="Action item not found")

        db.mark_action_item_done(action_item_id, payload.done)

        # Fetch updated item
        updated_rows = db.list_action_items()
        updated_item = next((r for r in updated_rows if r["id"] == action_item_id), None)
        if updated_item is None:
            raise HTTPException(status_code=500, detail="Failed to retrieve updated item")

        return ActionItemResponse(**updated_item)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail=f"Failed to update action item: {str(exc)}"
        )



from __future__ import annotations

from typing import List

from fastapi import APIRouter, HTTPException

from .. import db
from ..schemas import NoteCreate, NoteResponse


router = APIRouter(prefix="/notes", tags=["notes"])


@router.post("", response_model=NoteResponse, status_code=201)
def create_note(payload: NoteCreate) -> NoteResponse:
    """Create a new note."""
    try:
        note_id = db.insert_note(payload.content)
        note = db.get_note(note_id)
        if note is None:
            raise HTTPException(status_code=500, detail="Failed to retrieve created note")
        return NoteResponse(**note)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to create note: {str(exc)}")


@router.get("/{note_id}", response_model=NoteResponse)
def get_single_note(note_id: int) -> NoteResponse:
    """Get a single note by ID."""
    try:
        row = db.get_note(note_id)
        if row is None:
            raise HTTPException(status_code=404, detail="Note not found")
        return NoteResponse(**row)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to retrieve note: {str(exc)}")


@router.get("", response_model=List[NoteResponse])
def list_all_notes() -> List[NoteResponse]:
    """List all notes."""
    try:
        rows = db.list_notes()
        return [NoteResponse(**row) for row in rows]
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to list notes: {str(exc)}")



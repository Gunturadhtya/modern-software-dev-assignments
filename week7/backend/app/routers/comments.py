from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy import asc, desc, select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Comment, Note
from ..schemas import CommentCreate, CommentPatch, CommentRead

router = APIRouter(prefix="/comments", tags=["comments"])


@router.get("/", response_model=list[CommentRead])
def list_comments(
    db: Session = Depends(get_db),
    note_id: Optional[int] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    sort: str = Query("-created_at"),
) -> list[CommentRead]:
    stmt = select(Comment)
    if note_id is not None:
        stmt = stmt.where(Comment.note_id == note_id)

    sort_field = sort.lstrip("-")
    order_fn = desc if sort.startswith("-") else asc
    if hasattr(Comment, sort_field):
        stmt = stmt.order_by(order_fn(getattr(Comment, sort_field)))
    else:
        stmt = stmt.order_by(desc(Comment.created_at))

    rows = db.execute(stmt.offset(skip).limit(limit)).scalars().all()
    return [CommentRead.model_validate(row) for row in rows]


@router.post("/", response_model=CommentRead, status_code=201)
def create_comment(payload: CommentCreate, db: Session = Depends(get_db)) -> CommentRead:
    note = db.get(Note, payload.note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")

    comment = Comment(note_id=payload.note_id, body=payload.body)
    db.add(comment)
    db.flush()
    db.refresh(comment)
    return CommentRead.model_validate(comment)


@router.get("/{comment_id}", response_model=CommentRead)
def get_comment(comment_id: int, db: Session = Depends(get_db)) -> CommentRead:
    comment = db.get(Comment, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    return CommentRead.model_validate(comment)


@router.patch("/{comment_id}", response_model=CommentRead)
def patch_comment(comment_id: int, payload: CommentPatch, db: Session = Depends(get_db)) -> CommentRead:
    comment = db.get(Comment, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")

    if payload.note_id is not None:
        note = db.get(Note, payload.note_id)
        if not note:
            raise HTTPException(status_code=404, detail="Note not found")
        comment.note_id = payload.note_id
    if payload.body is not None:
        comment.body = payload.body

    db.add(comment)
    db.flush()
    db.refresh(comment)
    return CommentRead.model_validate(comment)


@router.delete("/{comment_id}", status_code=204)
def delete_comment(comment_id: int, db: Session = Depends(get_db)) -> Response:
    comment = db.get(Comment, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    db.delete(comment)
    db.flush()
    return Response(status_code=204)

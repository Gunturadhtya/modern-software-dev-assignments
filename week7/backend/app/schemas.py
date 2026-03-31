from datetime import datetime

from pydantic import BaseModel


class NoteCreate(BaseModel):
    title: str
    content: str


class NoteRead(BaseModel):
    id: int
    title: str
    content: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class NotePatch(BaseModel):
    title: str | None = None
    content: str | None = None


class ActionItemCreate(BaseModel):
    description: str


class ActionItemRead(BaseModel):
    id: int
    description: str
    completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ActionItemPatch(BaseModel):
    description: str | None = None
    completed: bool | None = None


class CommentCreate(BaseModel):
    note_id: int
    body: str


class CommentRead(BaseModel):
    id: int
    note_id: int
    body: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CommentPatch(BaseModel):
    note_id: int | None = None
    body: str | None = None



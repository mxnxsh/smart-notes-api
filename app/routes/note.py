
from fastapi import APIRouter, Depends, Path, Query
from sqlalchemy.orm import Session
from typing import Annotated

from app.models.user import User
from app.utils.dependencies import get_current_user
from app.database import get_db
from app.models.note import Note
from app.schemas.note import (
    NoteCreate,
    NoteResponse,
    NoteCreateResponse,
    NotePatch,
    NoteListResponse
)
from app.core.logging import logger
from app.core.exceptions import CustomException

from app.services.ai.ai_factory import get_ai_provider
from app.schemas.ai import SummaryResponse
router = APIRouter()


@router.get("/")
def read_root():
    return {"message": "Smart Notes API is running"}


# Get all notes
@router.get("/notes", response_model=NoteListResponse)
def read_notes(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    category: str | None = Query(default=None),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    logger.info("Fetching notes for user: %s", current_user.id)

    db_query = db.query(Note).filter(
        Note.user_id == current_user.id
    )

    if category:
        db_query = db_query.filter(Note.category == category)

    if search:
        db_query = db_query.filter(
            (Note.title.ilike(f"%{search}%")) |
            (Note.content.ilike(f"%{search}%"))
        )

    total = db_query.count()

    notes = (
        db_query
        .order_by(Note.id)
        .offset(skip)
        .limit(limit)
        .all()
    )

    return {
        "items": notes,
        "total": total,
        "skip": skip,
        "limit": limit
    }


# Get note by ID
@router.get("/notes/{note_id}", response_model=NoteResponse)
def get_note_by_id(
    note_id: Annotated[int, Path(gt=0)],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    note = db.query(Note).filter(
        Note.id == note_id,
        Note.user_id == current_user.id
    ).first()

    if note is None:
        raise CustomException("Note not found", 404)

    return note


# Create note
@router.post("/notes", response_model=NoteCreateResponse)
def create_note(
    note: NoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    db_note = Note(
        title=note.title,
        content=note.content,
        category=note.category,
        user_id=current_user.id
    )

    try:
        db.add(db_note)
        db.commit()
        db.refresh(db_note)

    except Exception:
        db.rollback()
        logger.exception(
            "Error creating note for user: %s",
            current_user.id
        )
        raise CustomException("Error creating note", 500)

    return {
        "message": "Note created successfully",
        "note": db_note
    }


# Partially update note
@router.patch("/notes/{note_id}", response_model=NoteCreateResponse)
def update_note(
    note_id: Annotated[int, Path(gt=0)],
    note_update: NotePatch,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    note = db.query(Note).filter(
        Note.id == note_id,
        Note.user_id == current_user.id
    ).first()

    if note is None:
        raise CustomException("Note not found", 404)

    update_data = note_update.model_dump(exclude_unset=True)

    if not update_data:
        raise CustomException(
            "At least one field is required",
            400
        )

    for field, value in update_data.items():
        setattr(note, field, value)

    try:
        db.commit()
        db.refresh(note)

    except Exception:
        db.rollback()
        logger.exception(
            "Error updating note: %s",
            note_id
        )
        raise CustomException("Error updating note", 500)

    return {
        "message": "Note updated successfully",
        "note": note
    }


# Delete note
@router.delete("/notes/{note_id}")
def delete_note(
    note_id: Annotated[int, Path(gt=0)],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    note = db.query(Note).filter(
        Note.id == note_id,
        Note.user_id == current_user.id
    ).first()

    if note is None:
        raise CustomException("Note not found", 404)

    try:
        db.delete(note)
        db.commit()

    except Exception:
        db.rollback()
        logger.exception(
            "Error deleting note: %s",
            note_id
        )
        raise CustomException("Error deleting note", 500)

    return {"message": "Note deleted successfully"}




@router.post(
    "/notes/{note_id}/summarize",
    response_model=SummaryResponse
)
def summarize_existing_note(
    note_id: Annotated[int, Path(gt=0)],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    note = db.query(Note).filter(
        Note.id == note_id,
        Note.user_id == current_user.id
    ).first()

    if note is None:
        raise CustomException("Note not found", 404)

    try:
        ai = get_ai_provider()
        summary = ai.summarize(note.content)

        if not summary:
            raise ValueError("AI returned an empty summary")

    except ValueError as exc:
        raise CustomException(str(exc), 400)

    except Exception:
        logger.exception(
            "AI summarization failed for note: %s",
            note_id
        )
        raise CustomException("AI summarization failed", 500)

    return {
        "success": True,
        "note_id": note.id,
        "summary": summary
    }


import os
import shutil
from datetime import datetime
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException, status
from sqlalchemy.orm import Session

from database.sql import get_db
from models.register import Note
from utils.dependency import get_current_user
from schema.notes_schema import UploadNotesResponse, NoteResponse

router = APIRouter(prefix="/notes", tags=["Notes"])

ALLOWED_EXT = {".pdf", ".txt", ".docx", ".doc"}


def get_upload_dir() -> str:
    base = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    upload_dir = os.path.join(base, "uploads")
    os.makedirs(upload_dir, exist_ok=True)
    return upload_dir


def _validate_extension(filename: str) -> bool:
    _, ext = os.path.splitext(filename.lower())
    return ext in ALLOWED_EXT


@router.post("/upload", response_model=UploadNotesResponse)
async def upload_three_subjects(
    subject1: str = Form(...),
    file1: UploadFile = File(...),
    subject2: str | None = Form(None),
    file2: UploadFile | None = File(None),
    subject3: str | None = Form(None),
    file3: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """Upload up to three subject notes for the current user.

    At minimum `subject1` and `file1` must be provided.
    """
    upload_dir = get_upload_dir()

    pairs = [
        (subject1, file1),
        (subject2, file2),
        (subject3, file3),
    ]

    created_notes = []

    for subj, f in pairs:
        if not subj or not f:
            continue

        if not _validate_extension(f.filename):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f"File '{f.filename}' has unsupported extension")

        safe_name = f"{int(datetime.utcnow().timestamp())}_{current_user.id}_{os.path.basename(f.filename)}"
        dest_path = os.path.join(upload_dir, safe_name)

        try:
            contents = await f.read()
            with open(dest_path, "wb") as out:
                out.write(contents)
        finally:
            try:
                await f.close()
            except Exception:
                pass

        note = Note(user_id=current_user.id, subject=subj, filename=dest_path)
        db.add(note)
        db.commit()
        db.refresh(note)

        created_notes.append(note)

    if not created_notes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No valid subject+file pairs provided")

    return UploadNotesResponse(message="Notes uploaded successfully", notes=[NoteResponse.from_orm(n) for n in created_notes])


@router.get("/me", response_model=list[NoteResponse])
def get_my_notes(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    """Return all notes uploaded by the current user."""
    notes = db.query(Note).filter(Note.user_id == current_user.id).order_by(Note.uploaded_at.desc()).all()
    return [
        NoteResponse(
            id=n.id,
            user_id=n.user_id,
            subject=n.subject,
            filename=n.filename,
            uploaded_at=n.uploaded_at,
        )
        for n in notes
    ]

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class NoteResponse(BaseModel):
    id: int = Field(..., description="Note ID")
    user_id: int = Field(..., description="Owner user ID")
    subject: str = Field(..., description="Subject name")
    filename: str = Field(..., description="Stored filename/path")
    uploaded_at: datetime = Field(..., description="Upload timestamp")

    class Config:
        from_attributes = True


class UploadNotesResponse(BaseModel):
    message: str
    notes: Optional[list[NoteResponse]] = None

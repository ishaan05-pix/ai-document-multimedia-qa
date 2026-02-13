from __future__ import annotations

import os
from pathlib import Path
import uuid

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.db.session import get_db
from app.models.file import File as FileModel

router = APIRouter()


@router.get("/files")
def list_files(db: Session = Depends(get_db)):
    files = db.query(FileModel).order_by(FileModel.uploaded_at.desc()).all()
    return [
        {
            "file_id": str(item.id),
            "filename": item.filename,
            "media_kind": item.media_kind,
            "file_type": item.file_type,
            "uploaded_at": item.uploaded_at,
        }
        for item in files
    ]


@router.get("/media/{file_id}")
def get_media(file_id: str, db: Session = Depends(get_db)):
    try:
        file_uuid = uuid.UUID(file_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="Invalid file_id") from exc

    item = db.query(FileModel).filter(FileModel.id == file_uuid).first()
    if not item:
        raise HTTPException(status_code=404, detail="File not found")

    path = os.path.join(settings.UPLOAD_DIR, item.stored_name)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Stored file missing")

    return FileResponse(path=path, media_type=item.file_type, filename=Path(item.filename).name)

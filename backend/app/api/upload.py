from __future__ import annotations

from pathlib import Path
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.file import File as FileModel
from app.schemas import UploadResponse
from app.services.embedding_service import embed_text
from app.services.media_service import detect_media_kind, extract_chunks_for_file, save_upload_file
from app.services.vector_service import upsert_chunks

router = APIRouter()


@router.post("", response_model=UploadResponse)
async def upload_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")

    try:
        media_kind = detect_media_kind(file.filename)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    file_id, stored_path = save_upload_file(file)
    chunks, transcript_text = extract_chunks_for_file(stored_path, media_kind)
    if not chunks:
        raise HTTPException(status_code=400, detail="No extractable content found in file")

    db_file = FileModel(
        id=uuid.UUID(file_id),
        filename=Path(file.filename).name,
        stored_name=Path(stored_path).name,
        file_type=file.content_type or "application/octet-stream",
        media_kind=media_kind,
        transcript_text=transcript_text,
    )
    db.add(db_file)
    db.commit()

    indexed = upsert_chunks(chunks=chunks, file_id=file_id, media_kind=media_kind, embed_function=embed_text)

    return UploadResponse(
        file_id=file_id,
        filename=db_file.filename,
        media_kind=media_kind,
        chunks_indexed=indexed,
    )

from __future__ import annotations

import os
import shutil
import uuid
from pathlib import Path

from fastapi import UploadFile
from pypdf import PdfReader

from app.config import settings
from app.services.chunking_service import chunk_transcript_segments, chunk_text

PDF_EXTENSIONS = {".pdf"}
AUDIO_EXTENSIONS = {".mp3", ".wav", ".m4a", ".flac", ".ogg"}
VIDEO_EXTENSIONS = {".mp4", ".mov", ".mkv", ".webm"}

_whisper_model = None


def detect_media_kind(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext in PDF_EXTENSIONS:
        return "pdf"
    if ext in AUDIO_EXTENSIONS:
        return "audio"
    if ext in VIDEO_EXTENSIONS:
        return "video"
    raise ValueError(f"Unsupported file type: {ext or 'unknown'}")


def save_upload_file(file: UploadFile) -> tuple[str, str]:
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    file_id = str(uuid.uuid4())
    safe_name = f"{file_id}_{Path(file.filename).name}"
    destination = os.path.join(settings.UPLOAD_DIR, safe_name)

    with open(destination, "wb") as output:
        shutil.copyfileobj(file.file, output)

    return file_id, destination


def extract_pdf_text(path: str) -> str:
    reader = PdfReader(path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() or ""
    return text


def _get_whisper_model():
    global _whisper_model
    if _whisper_model is None:
        import whisper

        _whisper_model = whisper.load_model(settings.WHISPER_MODEL)
    return _whisper_model


def transcribe_media(path: str) -> dict:
    model = _get_whisper_model()
    return model.transcribe(path)


def extract_chunks_for_file(path: str, media_kind: str) -> tuple[list[dict], str | None]:
    if media_kind == "pdf":
        text = extract_pdf_text(path)
        return chunk_text(text), None

    transcript = transcribe_media(path)
    segments = transcript.get("segments", [])
    text = transcript.get("text") or ""
    return chunk_transcript_segments(segments), text


def format_seconds(seconds: float) -> str:
    total = int(max(0.0, seconds))
    h = total // 3600
    m = (total % 3600) // 60
    s = total % 60
    return f"{h:02d}:{m:02d}:{s:02d}"

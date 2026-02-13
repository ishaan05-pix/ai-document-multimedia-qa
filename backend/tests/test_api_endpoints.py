import io
import os

from fastapi.testclient import TestClient

from app.main import app
from app.api import upload, chat, summary, timestamps


class FakeDB:
    def add(self, _):
        return None

    def commit(self):
        return None


client = TestClient(app)


def _override_db():
    yield FakeDB()


def test_root_and_health():
    root = client.get("/")
    health = client.get("/health")

    assert root.status_code == 200
    assert health.status_code == 200


def test_upload_endpoint(monkeypatch):
    app.dependency_overrides[upload.get_db] = _override_db

    monkeypatch.setattr(upload, "detect_media_kind", lambda _: "pdf")
    monkeypatch.setattr(upload, "save_upload_file", lambda _: ("123e4567-e89b-12d3-a456-426614174000", "uploads/test.pdf"))
    monkeypatch.setattr(
        upload,
        "extract_chunks_for_file",
        lambda *_: ([{"chunk_index": 0, "text": "chunk", "start_time": None, "end_time": None}], None),
    )
    monkeypatch.setattr(upload, "upsert_chunks", lambda **kwargs: 1)

    file_content = io.BytesIO(b"%PDF-1.4 fake")
    response = client.post(
        "/api/upload",
        files={"file": ("test.pdf", file_content, "application/pdf")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["chunks_indexed"] == 1
    assert body["media_kind"] == "pdf"

    app.dependency_overrides = {}


def test_chat_endpoint(monkeypatch):
    monkeypatch.setattr(
        chat,
        "search_similar_chunks",
        lambda **kwargs: [
            {"text": "A", "score": 0.9, "start_time": 12.0, "end_time": 15.0},
            {"text": "B", "score": 0.8, "start_time": None, "end_time": None},
        ],
    )
    monkeypatch.setattr(chat, "generate_answer", lambda **kwargs: "final answer")

    response = client.post("/api/chat", json={"question": "What?", "file_id": "f1", "top_k": 2})

    assert response.status_code == 200
    data = response.json()
    assert data["answer"] == "final answer"
    assert data["timestamp"] == 12.0
    assert len(data["sources"]) == 2


def test_summary_endpoint(monkeypatch):
    monkeypatch.setattr(summary, "get_file_chunks", lambda **kwargs: [{"text": "one"}, {"text": "two"}])
    monkeypatch.setattr(summary, "summarize_text", lambda text: f"summary:{text}")

    response = client.post("/api/summary", json={"file_id": "f1"})

    assert response.status_code == 200
    assert "summary:" in response.json()["summary"]


def test_timestamps_endpoint(monkeypatch):
    monkeypatch.setattr(
        timestamps,
        "find_topic_timestamps",
        lambda **kwargs: [
            {"start_time": 5.0, "end_time": 9.0, "text": "segment", "score": 0.88}
        ],
    )

    response = client.post("/api/timestamps", json={"file_id": "f1", "topic": "intro", "top_k": 1})

    assert response.status_code == 200
    body = response.json()
    assert body["matches"][0]["start_hhmmss"] == "00:00:05"
    assert body["media_url"] == "/api/media/f1"

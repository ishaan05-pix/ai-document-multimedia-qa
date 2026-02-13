import io
import uuid
from types import SimpleNamespace

from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.main import app
from app.api import chat, files, summary, timestamps, upload


class DummyQuery:
    def __init__(self, rows=None, first_item=None):
        self._rows = rows or []
        self._first = first_item

    def order_by(self, *_):
        return self

    def all(self):
        return self._rows

    def filter(self, *_):
        return self

    def first(self):
        return self._first


class DummyDB:
    def __init__(self, rows=None, first_item=None):
        self.rows = rows or []
        self.first_item = first_item

    def query(self, _):
        return DummyQuery(rows=self.rows, first_item=self.first_item)


def test_chat_no_chunks(monkeypatch):
    monkeypatch.setattr(chat, "search_similar_chunks", lambda **kwargs: [])
    client = TestClient(app)
    response = client.post("/api/chat", json={"question": "What", "file_id": "f", "top_k": 1})
    assert response.status_code == 200
    assert "could not find" in response.json()["answer"].lower()


def test_summary_not_found(monkeypatch):
    monkeypatch.setattr(summary, "get_file_chunks", lambda **kwargs: [])
    client = TestClient(app)
    response = client.post("/api/summary", json={"file_id": "f"})
    assert response.status_code == 404


def test_timestamps_empty(monkeypatch):
    monkeypatch.setattr(timestamps, "find_topic_timestamps", lambda **kwargs: [])
    client = TestClient(app)
    response = client.post("/api/timestamps", json={"file_id": "f", "topic": "abc", "top_k": 2})
    assert response.status_code == 200
    assert response.json()["matches"] == []


def test_upload_invalid_type(monkeypatch):
    def _raise(_):
        raise ValueError("Unsupported file type")

    monkeypatch.setattr(upload, "detect_media_kind", _raise)

    class FakeDB:
        def add(self, _):
            pass

        def commit(self):
            pass

    app.dependency_overrides[upload.get_db] = lambda: iter([FakeDB()])
    client = TestClient(app)

    response = client.post(
        "/api/upload",
        files={"file": ("a.zip", io.BytesIO(b"x"), "application/zip")},
    )
    assert response.status_code == 400
    app.dependency_overrides = {}


def test_files_list_direct():
    rows = [
        SimpleNamespace(
            id=uuid.uuid4(),
            filename="f.pdf",
            media_kind="pdf",
            file_type="application/pdf",
            uploaded_at="now",
        )
    ]
    out = files.list_files(db=DummyDB(rows=rows))
    assert len(out) == 1
    assert out[0]["filename"] == "f.pdf"


def test_files_get_media_invalid_uuid():
    try:
        files.get_media(file_id="bad", db=DummyDB())
        assert False, "Expected HTTPException"
    except HTTPException as exc:
        assert exc.status_code == 400


def test_files_get_media_not_found():
    try:
        files.get_media(file_id=str(uuid.uuid4()), db=DummyDB(first_item=None))
        assert False, "Expected HTTPException"
    except HTTPException as exc:
        assert exc.status_code == 404

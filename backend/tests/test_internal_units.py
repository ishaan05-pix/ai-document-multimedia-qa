import io
import os
from types import SimpleNamespace

from app import config, main
from app.db import session as db_session
from app.models.chunk import DocumentChunk
from app.models.file import File
from app.services import embedding_service, llm_service, media_service


def test_embedding_service_with_stub_model(monkeypatch):
    class DummyVec:
        def __init__(self, value):
            self.value = value

        def tolist(self):
            return self.value

    class DummyModel:
        def encode(self, payload):
            if isinstance(payload, list):
                return DummyVec([[0.1, 0.2] for _ in payload])
            return DummyVec([0.3, 0.4])

    monkeypatch.setattr(embedding_service, "_model", None)
    monkeypatch.setattr(embedding_service, "SentenceTransformer", lambda *_: DummyModel())

    assert embedding_service.embed_text("x") == [0.3, 0.4]
    assert embedding_service.embed_texts(["a", "b"]) == [[0.1, 0.2], [0.1, 0.2]]


def test_media_save_upload_file(tmp_path, monkeypatch):
    monkeypatch.setattr(media_service.settings, "UPLOAD_DIR", str(tmp_path))
    upload_file = SimpleNamespace(filename="sample.pdf", file=io.BytesIO(b"123"))
    file_id, path = media_service.save_upload_file(upload_file)

    assert file_id
    assert os.path.exists(path)


def test_media_transcribe_with_stub_model(monkeypatch):
    class DummyWhisper:
        def transcribe(self, _):
            return {"text": "ok", "segments": []}

    monkeypatch.setattr(media_service, "_get_whisper_model", lambda: DummyWhisper())
    out = media_service.transcribe_media("dummy.mp3")
    assert out["text"] == "ok"


def test_llm_simple_summary_short_text():
    assert llm_service._simple_fallback_summary("short") == "short"


def test_config_as_int_handles_bad_values(monkeypatch):
    monkeypatch.setenv("SOME_INT", "bad")
    assert config._as_int("SOME_INT", 7) == 7


def test_db_get_db_closes_session(monkeypatch):
    closed = {"value": False}

    class Dummy:
        def close(self):
            closed["value"] = True

    monkeypatch.setattr(db_session, "SessionLocal", lambda: Dummy())
    gen = db_session.get_db()
    _ = next(gen)
    try:
        next(gen)
    except StopIteration:
        pass

    assert closed["value"] is True


def test_main_create_tables_handles_exception(monkeypatch):
    class DummyMeta:
        def create_all(self, **_):
            raise RuntimeError("db down")

    monkeypatch.setattr(main.Base, "metadata", DummyMeta())
    main.create_tables()


def test_models_are_importable_and_have_tablenames():
    assert File.__tablename__ == "files"
    assert DocumentChunk.__tablename__ == "document_chunks"

from app.services import media_service


def test_detect_media_kind_supported_extensions():
    assert media_service.detect_media_kind("x.pdf") == "pdf"
    assert media_service.detect_media_kind("x.mp3") == "audio"
    assert media_service.detect_media_kind("x.mp4") == "video"


def test_detect_media_kind_unsupported_extension():
    try:
        media_service.detect_media_kind("x.zip")
        assert False, "Expected ValueError"
    except ValueError as exc:
        assert "Unsupported" in str(exc)


def test_format_seconds():
    assert media_service.format_seconds(0) == "00:00:00"
    assert media_service.format_seconds(65) == "00:01:05"
    assert media_service.format_seconds(3661) == "01:01:01"


def test_extract_chunks_for_file_pdf(monkeypatch):
    monkeypatch.setattr(media_service, "extract_pdf_text", lambda _: "hello " * 250)
    chunks, transcript = media_service.extract_chunks_for_file("dummy.pdf", "pdf")

    assert transcript is None
    assert len(chunks) > 0
    assert "text" in chunks[0]


def test_extract_chunks_for_file_media(monkeypatch):
    monkeypatch.setattr(
        media_service,
        "transcribe_media",
        lambda _: {
            "text": "hello world",
            "segments": [{"start": 0.0, "end": 2.0, "text": "hello"}],
        },
    )
    chunks, transcript = media_service.extract_chunks_for_file("dummy.mp3", "audio")

    assert transcript == "hello world"
    assert chunks[0]["start_time"] == 0.0

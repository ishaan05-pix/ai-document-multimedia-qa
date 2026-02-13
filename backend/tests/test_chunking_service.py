from app.services.chunking_service import chunk_text, chunk_transcript_segments


def test_chunk_text_splits_with_overlap():
    text = "a" * 1200
    chunks = chunk_text(text, chunk_size=500, overlap=100)

    assert len(chunks) >= 2
    assert chunks[0]["chunk_index"] == 0
    assert chunks[0]["start_time"] is None
    assert chunks[0]["end_time"] is None


def test_chunk_text_empty_returns_no_chunks():
    assert chunk_text("   ") == []


def test_chunk_transcript_segments_keeps_timestamps():
    segments = [
        {"start": 1.0, "end": 3.2, "text": "Hello"},
        {"start": 4.0, "end": 7.5, "text": "World"},
    ]
    chunks = chunk_transcript_segments(segments)

    assert len(chunks) == 2
    assert chunks[1]["chunk_index"] == 1
    assert chunks[1]["start_time"] == 4.0
    assert chunks[1]["end_time"] == 7.5

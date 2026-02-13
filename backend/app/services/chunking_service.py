from __future__ import annotations


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 75) -> list[dict]:
    clean = " ".join(text.split())
    if not clean:
        return []

    chunks: list[dict] = []
    start = 0
    idx = 0
    step = max(1, chunk_size - overlap)

    while start < len(clean):
        end = min(len(clean), start + chunk_size)
        chunk_text_value = clean[start:end]
        chunks.append(
            {
                "chunk_index": idx,
                "text": chunk_text_value,
                "start_time": None,
                "end_time": None,
            }
        )
        idx += 1
        start += step

    return chunks


def chunk_transcript_segments(segments: list[dict]) -> list[dict]:
    chunks: list[dict] = []
    for idx, segment in enumerate(segments):
        text = (segment.get("text") or "").strip()
        if not text:
            continue
        chunks.append(
            {
                "chunk_index": idx,
                "text": text,
                "start_time": float(segment.get("start", 0.0)),
                "end_time": float(segment.get("end", 0.0)),
            }
        )
    return chunks

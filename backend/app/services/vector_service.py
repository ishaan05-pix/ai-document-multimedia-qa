from __future__ import annotations

import re
import uuid

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PointStruct,
    VectorParams,
)

from app.config import settings

COLLECTION_NAME = settings.QDRANT_COLLECTION

client = QdrantClient(
    url=settings.QDRANT_URL,
    api_key=settings.QDRANT_API_KEY,
    check_compatibility=False,
)


def ensure_collection() -> None:
    collections = client.get_collections().collections
    existing = {c.name for c in collections}
    if COLLECTION_NAME not in existing:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=settings.VECTOR_SIZE, distance=Distance.COSINE),
        )


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def _lexical_score(query: str, text: str) -> float:
    q_tokens = _tokenize(query)
    if not q_tokens:
        return 0.0
    t_tokens = _tokenize(text)
    if not t_tokens:
        return 0.0
    overlap = len(q_tokens.intersection(t_tokens))
    return overlap / len(q_tokens)


def _combined_score(query: str, text: str, vector_score: float | None) -> float:
    semantic = float(vector_score) if vector_score is not None else 0.0
    lexical = _lexical_score(query, text)
    return (0.8 * semantic) + (0.2 * lexical)


def _file_filter(file_id: str) -> Filter:
    return Filter(
        must=[FieldCondition(key="file_id", match=MatchValue(value=file_id))],
    )


def upsert_chunks(
    chunks: list[dict],
    file_id: str,
    media_kind: str,
    embed_function,
) -> int:
    ensure_collection()
    points: list[PointStruct] = []

    for chunk in chunks:
        vector = embed_function(chunk["text"])
        points.append(
            PointStruct(
                id=str(uuid.uuid4()),
                vector=vector,
                payload={
                    "file_id": file_id,
                    "text": chunk["text"],
                    "chunk_index": chunk.get("chunk_index", 0),
                    "start_time": chunk.get("start_time"),
                    "end_time": chunk.get("end_time"),
                    "media_kind": media_kind,
                },
            )
        )

    if points:
        client.upsert(collection_name=COLLECTION_NAME, points=points)
    return len(points)


def search_similar_chunks(query: str, file_id: str, embed_fn, limit: int = 5) -> list[dict]:
    ensure_collection()
    query_vector = embed_fn(query)
    query_filter = _file_filter(file_id)
    candidate_limit = min(max(limit * 4, 12), 60)

    # qdrant-client API differs across versions:
    # - older: client.search(...)
    # - newer: client.query_points(...)
    try:
        hits = client.search(
            collection_name=COLLECTION_NAME,
            query_vector=query_vector,
            query_filter=query_filter,
            limit=candidate_limit,
        )
    except AttributeError:
        response = client.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            query_filter=query_filter,
            limit=candidate_limit,
        )
        hits = response.points

    results = []
    seen_texts: set[str] = set()
    for hit in hits:
        payload = hit.payload or {}
        text = payload.get("text")
        if not text:
            continue
        compact = " ".join(text.split())
        if not compact or compact in seen_texts:
            continue
        seen_texts.add(compact)
        vector_score = getattr(hit, "score", None)
        combined = _combined_score(query=query, text=compact, vector_score=vector_score)
        results.append(
            {
                "text": compact,
                "score": vector_score,
                "combined_score": combined,
                "start_time": payload.get("start_time"),
                "end_time": payload.get("end_time"),
                "chunk_index": payload.get("chunk_index") or 0,
            }
        )

    results.sort(
        key=lambda item: (
            item.get("combined_score", 0.0),
            item.get("score", 0.0) or 0.0,
            -int(item.get("chunk_index") or 0),
        ),
        reverse=True,
    )
    return results[:limit]


def get_file_chunks(file_id: str, limit: int = 200) -> list[dict]:
    ensure_collection()
    points, _ = client.scroll(
        collection_name=COLLECTION_NAME,
        scroll_filter=_file_filter(file_id),
        limit=limit,
        with_payload=True,
        with_vectors=False,
    )

    chunks = []
    for point in points:
        payload = point.payload or {}
        text = payload.get("text")
        if text:
            chunks.append(
                {
                    "text": text,
                    "chunk_index": payload.get("chunk_index") or 0,
                    "start_time": payload.get("start_time"),
                    "end_time": payload.get("end_time"),
                }
            )

    chunks.sort(key=lambda c: c["chunk_index"])
    return chunks


def find_topic_timestamps(file_id: str, topic: str, embed_fn, limit: int = 5) -> list[dict]:
    results = search_similar_chunks(query=topic, file_id=file_id, embed_fn=embed_fn, limit=limit)
    timestamped = [
        result
        for result in results
        if result.get("start_time") is not None and result.get("end_time") is not None
    ]
    return timestamped

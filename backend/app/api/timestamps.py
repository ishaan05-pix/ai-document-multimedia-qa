from fastapi import APIRouter

from app.schemas import TopicTimestamp, TopicTimestampRequest, TopicTimestampResponse
from app.services.embedding_service import embed_text
from app.services.media_service import format_seconds
from app.services.vector_service import find_topic_timestamps

router = APIRouter()


@router.post("", response_model=TopicTimestampResponse)
async def topic_timestamps(request: TopicTimestampRequest):
    matches = find_topic_timestamps(
        file_id=request.file_id,
        topic=request.topic,
        embed_fn=embed_text,
        limit=request.top_k,
    )

    return TopicTimestampResponse(
        file_id=request.file_id,
        topic=request.topic,
        media_url=f"/api/media/{request.file_id}" if matches else None,
        matches=[
            TopicTimestamp(
                start_time=float(match["start_time"]),
                end_time=float(match["end_time"]),
                start_hhmmss=format_seconds(float(match["start_time"])),
                end_hhmmss=format_seconds(float(match["end_time"])),
                text=match["text"],
                score=match.get("score"),
            )
            for match in matches
        ],
    )

from fastapi import APIRouter

from app.schemas import ChatRequest, ChatResponse, ChatSource
from app.services.embedding_service import embed_text
from app.services.llm_service import generate_answer
from app.services.vector_service import search_similar_chunks

router = APIRouter()


@router.post("", response_model=ChatResponse)
async def chat(request: ChatRequest):
    chunks = search_similar_chunks(
        query=request.question,
        file_id=request.file_id,
        embed_fn=embed_text,
        limit=request.top_k,
    )

    if not chunks:
        return ChatResponse(
            question=request.question,
            answer="I could not find the answer in the document.",
            timestamp=None,
            media_url=None,
            sources=[],
        )

    answer = generate_answer(question=request.question, context_chunks=[c["text"] for c in chunks])

    first_timestamp = next(
        (c.get("start_time") for c in chunks if c.get("start_time") is not None),
        None,
    )

    return ChatResponse(
        question=request.question,
        answer=answer,
        timestamp=first_timestamp,
        media_url=f"/api/media/{request.file_id}" if first_timestamp is not None else None,
        sources=[
            ChatSource(
                text=chunk["text"],
                score=chunk.get("score"),
                start_time=chunk.get("start_time"),
                end_time=chunk.get("end_time"),
            )
            for chunk in chunks
        ],
    )

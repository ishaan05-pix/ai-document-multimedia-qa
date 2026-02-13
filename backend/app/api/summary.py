from fastapi import APIRouter, HTTPException

from app.schemas import SummaryRequest, SummaryResponse
from app.services.llm_service import summarize_text
from app.services.vector_service import get_file_chunks

router = APIRouter()


@router.post("", response_model=SummaryResponse)
async def summarize(request: SummaryRequest):
    chunks = get_file_chunks(file_id=request.file_id)
    if not chunks:
        raise HTTPException(status_code=404, detail="No chunks found for file")

    combined = "\n".join(chunk["text"] for chunk in chunks)
    summary = summarize_text(combined)

    return SummaryResponse(file_id=request.file_id, summary=summary)

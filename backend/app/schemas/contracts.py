from pydantic import BaseModel, Field


class UploadResponse(BaseModel):
    file_id: str
    filename: str
    media_kind: str
    chunks_indexed: int


class ChatRequest(BaseModel):
    question: str = Field(min_length=2)
    file_id: str
    top_k: int = Field(default=5, ge=1, le=15)


class ChatSource(BaseModel):
    text: str
    score: float | None = None
    start_time: float | None = None
    end_time: float | None = None


class ChatResponse(BaseModel):
    question: str
    answer: str
    timestamp: float | None = None
    media_url: str | None = None
    sources: list[ChatSource]


class SummaryRequest(BaseModel):
    file_id: str


class SummaryResponse(BaseModel):
    file_id: str
    summary: str


class TopicTimestampRequest(BaseModel):
    file_id: str
    topic: str = Field(min_length=2)
    top_k: int = Field(default=5, ge=1, le=15)


class TopicTimestamp(BaseModel):
    start_time: float
    end_time: float
    start_hhmmss: str
    end_hhmmss: str
    text: str
    score: float | None = None


class TopicTimestampResponse(BaseModel):
    file_id: str
    topic: str
    media_url: str | None = None
    matches: list[TopicTimestamp]

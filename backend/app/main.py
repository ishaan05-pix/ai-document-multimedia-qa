from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import chat, files, summary, timestamps, upload
from app.config import settings
from app.db.session import Base, engine

app = FastAPI(title=settings.APP_NAME)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def create_tables() -> None:
    try:
        Base.metadata.create_all(bind=engine)
    except Exception:
        # Keep startup alive for environments where DB is provisioned later.
        pass

app.include_router(upload.router, prefix="/api/upload", tags=["Upload"])
app.include_router(chat.router, prefix="/api/chat", tags=["Chat"])
app.include_router(summary.router, prefix="/api/summary", tags=["Summary"])
app.include_router(timestamps.router, prefix="/api/timestamps", tags=["Timestamps"])
app.include_router(files.router, prefix="/api", tags=["Files"])


@app.get("/")
def root():
    return {"message": "AI Document & Multimedia Q&A Backend Running"}


@app.get("/health")
def health():
    return {"status": "ok", "env": settings.APP_ENV}

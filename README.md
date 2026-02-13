# AI-Powered Document & Multimedia Q&A Web Application

Production-ready full-stack application for uploading PDF/audio/video files, asking context-grounded questions, generating summaries, extracting topic timestamps, and playing media from relevant timestamps.

## 1. Problem Statement
This project solves document and multimedia understanding workflows using Retrieval-Augmented Generation (RAG):
- Upload files
- Extract and index content
- Ask questions against uploaded content
- Summarize content
- Find topic-specific timestamps in audio/video
- Jump playback to relevant moments

## 2. Features
- PDF, audio, and video upload
- Automatic text extraction/transcription
  - PDF: `pypdf`
  - Audio/Video: Whisper ASR
- Embedding generation using `sentence-transformers/all-MiniLM-L6-v2`
- Vector indexing and semantic retrieval with Qdrant
- LLM-based Q&A (Mistral API) using retrieved chunks + user question
- Summary generation endpoint
- Topic timestamp retrieval for media files
- Frontend media player with one-click timestamp seek (`Play`)
- Dockerized multi-service environment
- CI pipeline with backend tests + frontend build
- Automated backend test coverage >= 95%

## 3. Tech Stack
### Backend
- FastAPI
- SQLAlchemy
- PostgreSQL
- Qdrant
- Redis
- SentenceTransformers
- Whisper
- Requests (Mistral API)

### Frontend
- React
- Vite

### DevOps
- Docker, Docker Compose
- GitHub Actions
- Pytest + pytest-cov

## 4. Architecture (High Level)
1. User uploads file via frontend
2. Backend detects media type and extracts text/transcript
3. Text is chunked and embedded
4. Embeddings are upserted into Qdrant with metadata
5. On chat request:
   - User question is embedded
   - Relevant chunks are retrieved via semantic search
   - Retrieved chunks + question are sent to LLM
   - Answer is returned to frontend
6. For timestamps:
   - Topic is embedded and searched
   - Matching timestamped chunks are returned
   - Frontend seeks media player to selected timestamp

## 5. Project Structure
```text
.
+-- backend/
¦   +-- app/
¦   ¦   +-- api/
¦   ¦   +-- db/
¦   ¦   +-- models/
¦   ¦   +-- schemas/
¦   ¦   +-- services/
¦   +-- tests/
¦   +-- Dockerfile
¦   +-- requirements.txt
¦   +-- .env.example
+-- frontend/
¦   +-- src/
¦   +-- Dockerfile
¦   +-- package.json
+-- .github/workflows/ci.yml
+-- docker-compose.yml
+-- README.md
```

## 6. Setup & Run
### Prerequisites
- Docker Desktop
- Docker Compose v2

### Environment
Create `backend/.env` from template:
```bash
cp backend/.env.example backend/.env
```

Set required key:
```env
MISTRAL_API_KEY=your_real_mistral_key
```

### Run all services
```bash
docker compose up --build
```

### Access
- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`
- API Docs (Swagger): `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`

## 7. API Reference
### Upload
- `POST /api/upload`
- Multipart form field: `file`
- Supported extensions: `.pdf, .mp3, .wav, .m4a, .flac, .ogg, .mp4, .mov, .mkv, .webm`

### List files
- `GET /api/files`

### Stream media
- `GET /api/media/{file_id}`

### Chat
- `POST /api/chat`
```json
{
  "question": "What projects has Ishaan worked on?",
  "file_id": "<uuid>",
  "top_k": 8
}
```

### Summary
- `POST /api/summary`
```json
{
  "file_id": "<uuid>"
}
```

### Topic timestamps
- `POST /api/timestamps`
```json
{
  "file_id": "<uuid>",
  "topic": "QuickBooks integration",
  "top_k": 5
}
```

## 8. Testing & Coverage
Run backend tests:
```bash
docker compose run --rm backend pytest
```

Current status:
- Tests passing: `40 passed`
- Coverage gate: `--cov-fail-under=95`
- Achieved coverage: `95%+`

## 9. CI/CD
GitHub Actions workflow: `.github/workflows/ci.yml`

Pipeline jobs:
- Backend tests with coverage
- Frontend production build

## 10. Assignment Requirement Mapping
### Backend
- Python backend (FastAPI): ?
- LLM-powered chatbot: ?
- ASR for audio/video (Whisper): ?
- Persistent storage (PostgreSQL) + vector DB (Qdrant): ?
- Automated testing with high coverage: ? (95%+)
- Dockerfile: ?
- CI/CD (GitHub Actions): ?

### Frontend
- React UI: ?
- Upload interface: ?
- Chat interface: ?
- Summary display: ?
- Timestamp results: ?
- Play-from-timestamp button: ?

### Infrastructure
- Docker Compose multi-container setup: ?
- Cloud deployment: Optional (not included in this local submission) ?

### Bonus
- Vector search: ? (Qdrant)
- Redis integrated for infra baseline: ?
- Multi-user auth/rate limiting/streaming: Not implemented in this version ?

## 11. Demo Walkthrough Script (for submission video)
1. Show architecture quickly (30-45 sec)
2. Run app with Docker Compose
3. Upload one PDF and one media file
4. Ask 2-3 questions and show grounded answers
5. Generate summary and show scrollable output
6. Query topic timestamps and click `Play`
7. Show test run + coverage
8. Show CI workflow and passing checks

## 12. Deliverables
- GitHub Repository: `<add-your-repo-link>`
- Demo Video URL (YouTube/Drive): `<add-your-video-link>`
- API documentation: Swagger at `/docs`
- Test coverage proof: terminal screenshot / CI logs

## 13. Security & Notes
- Never commit real API keys.
- Keep `backend/.env` local only.
- Rotate keys if exposed.
- First Whisper transcription can be slow on CPU.

---
If you want, I can also prepare:
1. a one-page architecture diagram (PNG)
2. a polished `REPORT.md` for recruiters/interviewers
3. a 6-minute voiceover script for your demo video

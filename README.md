# RAGForge

RAGForge is a local RAG engineering workspace for document ingestion, hybrid retrieval, grounded chat, and retrieval evaluation.

## Architecture

- **Frontend:** Next.js 16 App Router, React, TypeScript, Tailwind CSS, and Lucide icons.
- **API:** FastAPI under `backend.api.main:app`.
- **Storage:** PostgreSQL with pgvector, accessed through async SQLAlchemy.
- **Ingestion:** PDF, TXT, and Markdown loaders, chunking, Sentence Transformers embeddings, and checksum deduplication.
- **Retrieval and generation:** semantic plus BM25 retrieval, reciprocal rank fusion, context construction, and Gemini.
- **Evaluation:** benchmark dataset with Precision@K, Recall@K, MRR, and Hit Rate@K.

The browser calls same-origin Next.js route handlers under `/api`. Those handlers forward requests to FastAPI, so browser CORS settings are not part of normal frontend requests. Set `API_BASE_URL` for the Next.js server when FastAPI is not at `http://127.0.0.1:8000`.

## Local setup

1. Start PostgreSQL with pgvector:

   ```bash
   docker compose up -d postgres
   ```

2. Create and activate a Python environment, then install dependencies:

   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # macOS/Linux: source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

3. Create `.env` in the repository root and configure `GEMINI_API_KEY`. Optional settings include `GEMINI_MODEL` and `DATABASE_URL`. Keep this file out of source control.

4. Initialize the database using the project’s existing initializer, then launch FastAPI:

   ```bash
   python -m backend.core.init_db
   python -m uvicorn backend.api.main:app --reload
   ```

   The API listens at `http://127.0.0.1:8000`; health is available at `/health` and API documentation at `/docs`.

5. In another terminal, launch the frontend:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

   Open `http://localhost:3000`.

## Frontend routes

- `/` — live document and chunk totals, backend health, recent documents, and workflow shortcuts. Query totals are identified as untracked because query history is not persisted.
- `/documents` — upload PDF/TXT/Markdown files, view ingestion results and chunk counts, and delete indexed documents after confirmation.
- `/chat` — ask questions, optionally filter to one indexed document, inspect source references and retrieval statistics, and clear the current in-memory conversation.
- `/evaluation` — execute the configured benchmark for semantic, BM25, and hybrid retrieval and compare measured metrics and durations.
- `/settings` — backend connection and supported file types.

## API endpoints

- `GET /health`
- `POST /api/query`
- `GET /api/documents`
- `POST /api/documents` (multipart field: `file`)
- `DELETE /api/documents/{document_id}`
- `GET /api/dashboard`
- `POST /api/evaluation?top_k=3&repetitions=1`

Uploads are processed synchronously, so the progress bar reports bytes sent; the processing state remains visible while chunking and embeddings finish. Duplicate file contents follow the existing checksum behavior and reuse the indexed record.

## Validation

Run frontend lint and production build from `frontend/`:

```bash
npm run lint
npm run build
```

Run backend tests from the repository root:

```bash
python -m pytest
```

The evaluation API uses the chunk IDs in `backend/evaluation/dataset.py`. It returns a validation error when those reference chunks are absent from the connected database; it does not substitute or fabricate benchmark results.

## Current limitations

- Query analytics and persisted conversation history do not exist in the current backend, so the dashboard labels query volume as untracked and chat state lives only in the current page session.
- Document source references include title, page, and chunk identifiers. The query schema does not return chunk text snippets, so source expansion cannot display passage excerpts.
- Uploads and evaluations run synchronously. Large ingestion or benchmark workloads may need background jobs for a deployed multi-user service.
- The configured benchmark references a fixed set of chunk IDs and may need a dataset matched to the current corpus.
- Settings currently report service connectivity and supported formats; backend secrets and database settings remain environment-managed.

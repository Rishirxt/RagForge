from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.dependencies import get_db
from backend.api.schemas.documents import DashboardResponse, DocumentResponse
from backend.core.models import Chunk, Document
from backend.ingestion.service import IngestionService
from backend.retrieval.bm25_retriever import BM25Retriever

router = APIRouter(prefix="/api", tags=["Documents"])
ALLOWED_SUFFIXES = {".pdf", ".txt", ".md"}


async def _document_response(session: AsyncSession, document: Document) -> DocumentResponse:
    count = await session.scalar(
        select(func.count(Chunk.id)).where(Chunk.document_id == document.id)
    )
    return DocumentResponse(
        id=document.id,
        title=document.title,
        source=document.source,
        file_type=document.file_type,
        created_at=document.created_at,
        chunk_count=count or 0,
        size_bytes=(document.metadata_ or {}).get("file_size", 0),
    )


@router.get("/documents", response_model=list[DocumentResponse])
async def list_documents(session: AsyncSession = Depends(get_db)):
    result = await session.execute(select(Document).order_by(Document.created_at.desc()))
    return [await _document_response(session, document) for document in result.scalars().all()]


@router.post("/documents", response_model=DocumentResponse, status_code=201)
async def upload_document(
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_db),
):
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        raise HTTPException(status_code=415, detail="Upload a PDF, TXT, or Markdown (.md) file.")

    temp_path = None
    file_size = 0
    try:
        with NamedTemporaryFile(suffix=suffix, delete=False) as temporary:
            temp_path = temporary.name
            while block := await file.read(1024 * 1024):
                temporary.write(block)
                file_size += len(block)
        document = await IngestionService().ingest(temp_path, session)
        document.title = Path(file.filename or "document").stem[:500]
        document.source = file.filename or document.source
        document.metadata_ = {**(document.metadata_ or {}), "file_size": file_size}
        await session.commit()
        return await _document_response(session, document)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=500, detail="Document ingestion failed.") from error
    finally:
        await file.close()
        if temp_path:
            Path(temp_path).unlink(missing_ok=True)


@router.delete("/documents/{document_id}", status_code=204)
async def delete_document(document_id: UUID, session: AsyncSession = Depends(get_db)):
    document = await session.get(Document, document_id)
    if document is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    await session.delete(document)
    await session.commit()
    BM25Retriever.invalidate(document_id)


@router.get("/dashboard", response_model=DashboardResponse)
async def dashboard(session: AsyncSession = Depends(get_db)):
    total_documents = await session.scalar(select(func.count(Document.id))) or 0
    total_chunks = await session.scalar(select(func.count(Chunk.id))) or 0
    result = await session.execute(
        select(Document).order_by(Document.created_at.desc()).limit(5)
    )
    recent = [await _document_response(session, document) for document in result.scalars().all()]
    return DashboardResponse(
        total_documents=total_documents,
        total_chunks=total_chunks,
        recent_documents=recent,
    )

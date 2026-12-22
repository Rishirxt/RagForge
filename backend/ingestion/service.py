from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from backend.chunking.boundary_chunker import BoundaryAwareChunker
from backend.chunking.repository import ChunkRepository
from backend.chunking.tokenizer import TokenCounter
from backend.embeddings.embedder import (
    EmbeddingGenerator,
    get_shared_embedding_generator,
)
from backend.embeddings.repository import EmbeddingRepository
from backend.retrieval.bm25_retriever import BM25Retriever
from backend.ingestion.pdf_loader import PDFLoader
from backend.ingestion.txt_loader import TXTLoader
from backend.ingestion.markdown_loader import MarkdownLoader
from backend.ingestion.repository import DocumentRepository


class IngestionService:

    def __init__(
        self,
        chunker: BoundaryAwareChunker | None = None,
        token_counter: TokenCounter | None = None,
        embedder: EmbeddingGenerator | None = None,
    ):
        self.pdf_loader = PDFLoader()
        self.txt_loader = TXTLoader()
        self.markdown_loader = MarkdownLoader()
        self.chunker = chunker or BoundaryAwareChunker()
        self.token_counter = token_counter or TokenCounter()
        self.embedder = (
            embedder
            if embedder is not None
            else get_shared_embedding_generator()
        )

    async def ingest(
        self,
        file_path: str,
        session: AsyncSession
    ):
        extension = Path(file_path).suffix.lower()

        if extension == ".pdf":
            document = self.pdf_loader.load(file_path)

        elif extension == ".txt":
            document = self.txt_loader.load(file_path)

        elif extension == ".md":
            document = self.markdown_loader.load(file_path)

        else:
            raise ValueError(
                f"Unsupported file type: {extension}"
            )

        if not document.text.strip():
            raise ValueError("Document contains no extractable text")

        if document.pages:
            chunks = []
            for page in document.pages:
                for page_chunk in self.chunker.chunk(page["text"]):
                    page_chunk.index = len(chunks)
                    page_chunk.metadata = {
                        **page_chunk.metadata,
                        "page_number": page["page_number"],
                    }
                    chunks.append(page_chunk)
        else:
            chunks = self.chunker.chunk(document.text)

        if not chunks:
            raise ValueError("Document contains no extractable text")

        for chunk in chunks:
            chunk.token_count = self.token_counter.count(chunk.text)

        embeddings = self.embedder.embed_batch(
            [chunk.text for chunk in chunks]
        )

        if len(embeddings) != len(chunks):
            raise ValueError("Every chunk must have one embedding")

        async with session.begin():
            existing_document = await DocumentRepository.get_by_checksum(
                session,
                document.checksum,
            )

            saved_document = existing_document
            if saved_document is None:
                saved_document = await DocumentRepository.save(
                    session,
                    document,
                )
            database_chunks = await ChunkRepository.replace_chunks(
                session,
                saved_document.id,
                chunks,
            )
            await EmbeddingRepository.save_embeddings(
                session,
                database_chunks,
                embeddings,
            )

        BM25Retriever.invalidate(saved_document.id)
        return saved_document

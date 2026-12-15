
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from backend.embeddings.embedder import (
    EmbeddingGenerator,
    get_shared_embedding_generator,
)
from backend.retrieval.repository import RetrievalRepository


class SemanticRetriever:

    def __init__(self, embedder: EmbeddingGenerator | None = None):
        self.embedder = (
            embedder
            if embedder is not None
            else get_shared_embedding_generator()
        )

    async def retrieve(
        self,
        session: AsyncSession,
        query: str,
        top_k: int = 5,
        document_id: UUID | None = None,
        query_embedding: list[float] | None = None,
    ):

        if not query.strip():
            raise ValueError("Query cannot be empty")

        if query_embedding is None:
            query_embedding = self.embedder.embed_text(query)

        results = await RetrievalRepository.search(
            session=session,
            query_embedding=query_embedding,
            top_k=top_k,
            document_id=document_id
        )

        retrieved_chunks = []

        for chunk, distance in results:
            retrieved_chunks.append({
                "chunk_id": str(chunk.id),
                "document_id": str(chunk.document_id),
                "chunk_index": chunk.chunk_index,
                "text": chunk.text,
                "metadata": chunk.metadata_ or {},
                "distance": float(distance)
            })

        return retrieved_chunks

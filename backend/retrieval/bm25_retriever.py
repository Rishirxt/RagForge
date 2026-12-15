
import re
import time
from uuid import UUID

from rank_bm25 import BM25Okapi
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.models import Chunk


class BM25Retriever:
    """Process-local cache; production deployments need shared invalidation."""

    CACHE_TTL_SECONDS = 300
    _index_cache: dict[
        UUID | None,
        tuple[list[dict], BM25Okapi | None]
    ] = {}
    _index_cache_time: dict[UUID | None, float] = {}

    @staticmethod
    def tokenize(text: str) -> list[str]:
        """Convert text into lowercase word tokens."""
        return re.findall(r"\b\w+\b", text.lower())

    async def prepare(
        self,
        session: AsyncSession,
        document_id: UUID | None = None,
        force_refresh: bool = False,
    ) -> int:
        """Load chunks and build the BM25 index once."""

        # Reuse existing index if available
        cached_at = self._index_cache_time.get(document_id)
        if (
            not force_refresh
            and document_id in self._index_cache
            and cached_at is not None
            and time.monotonic() - cached_at < self.CACHE_TTL_SECONDS
        ):
            return len(self._index_cache[document_id][0])

        # 1. Fetch chunks from PostgreSQL
        statement = select(Chunk).where(Chunk.text != "")

        if document_id is not None:
            statement = statement.where(
                Chunk.document_id == document_id
            )

        result = await session.execute(statement)
        chunks = list(result.scalars().all())

        # 2. Tokenize documents and store lightweight metadata
        valid_chunks = []
        tokenized_corpus = []

        for chunk in chunks:
            tokens = self.tokenize(chunk.text)

            if not tokens:
                continue

            tokenized_corpus.append(tokens)

            valid_chunks.append({
                "chunk_id": str(chunk.id),
                "document_id": str(chunk.document_id),
                "chunk_index": chunk.chunk_index,
                "text": chunk.text,
                "metadata": chunk.metadata_ or {},
            })

        # 3. Build the BM25 index
        bm25 = (
            BM25Okapi(tokenized_corpus)
            if tokenized_corpus
            else None
        )

        # 4. Save everything in memory
        self._index_cache[document_id] = (valid_chunks, bm25)
        self._index_cache_time[document_id] = time.monotonic()

        return len(valid_chunks)

    async def retrieve(
        self,
        session: AsyncSession,
        query: str,
        top_k: int = 5,
        document_id: UUID | None = None,
    ) -> list[dict]:

        if not query.strip():
            raise ValueError("Query cannot be empty.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        # Prepare only if the index isn't already cached
        await self.prepare(session, document_id)

        chunks, bm25 = self._index_cache[document_id]

        if bm25 is None:
            return []

        # 1. Tokenize query
        tokenized_query = self.tokenize(query)

        if not tokenized_query:
            return []

        # 2. Calculate BM25 scores using cached index
        scores = bm25.get_scores(tokenized_query)

        # 3. Rank chunks
        ranked_results = sorted(
            zip(chunks, scores),
            key=lambda item: item[1],
            reverse=True,
        )

        # 4. Return top-k results
        retrieved_chunks = []

        for chunk, score in ranked_results:
            if score <= 0:
                continue

            retrieved_chunks.append({
                **chunk,
                "score": float(score),
            })

            if len(retrieved_chunks) == top_k:
                break

        return retrieved_chunks

    @classmethod
    def invalidate(cls, document_id: UUID | None = None):
        """Clear cached indexes after documents or chunks change."""

        if document_id is None:
            cls._index_cache.clear()
            cls._index_cache_time.clear()
        else:
            cls._index_cache.pop(document_id, None)
            cls._index_cache_time.pop(document_id, None)
            cls._index_cache.pop(None, None)
            cls._index_cache_time.pop(None, None)

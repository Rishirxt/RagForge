
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from backend.retrieval.retriever import SemanticRetriever
from backend.retrieval.bm25_retriever import BM25Retriever


class HybridRetriever:

    def __init__(self, rrf_k: int = 60):
        self.semantic_retriever = SemanticRetriever()
        self.bm25_retriever = BM25Retriever()
        self.rrf_k = rrf_k

    async def retrieve(
        self,
        session: AsyncSession,
        query: str,
        top_k: int = 5,
        document_id: UUID | None = None,
        query_embedding: list[float] | None = None,
    ) -> list[dict]:

        if not query.strip():
            raise ValueError("Query cannot be empty.")

        if top_k <= 0:
            raise ValueError("top_k must be greater than zero.")

        candidate_k = max(top_k * 3, 10)

        # Semantic retrieval reuses the supplied embedding
        vector_results = await self.semantic_retriever.retrieve(
            session=session,
            query=query,
            top_k=candidate_k,
            document_id=document_id,
            query_embedding=query_embedding,
        )

        # BM25 does not need embeddings
        bm25_results = await self.bm25_retriever.retrieve(
            session=session,
            query=query,
            top_k=candidate_k,
            document_id=document_id,
        )

        fused_results = {}

        def add_result(result, rank, source):

            chunk_id = result["chunk_id"]

            if chunk_id not in fused_results:
                fused_results[chunk_id] = {
                    "chunk_id": chunk_id,
                    "document_id": result["document_id"],
                    "chunk_index": result["chunk_index"],
                    "text": result["text"],
                    "rrf_score": 0.0,
                    "vector_rank": None,
                    "bm25_rank": None,
                    "vector_distance": None,
                    "bm25_score": None,
                    "metadata": result.get("metadata") or {},
                }

            entry = fused_results[chunk_id]

            entry["rrf_score"] += 1 / (self.rrf_k + rank)

            if source == "vector":
                entry["vector_rank"] = rank
                entry["vector_distance"] = result["distance"]

            elif source == "bm25":
                entry["bm25_rank"] = rank
                entry["bm25_score"] = result["score"]

        for rank, result in enumerate(vector_results, start=1):
            add_result(result, rank, "vector")

        for rank, result in enumerate(bm25_results, start=1):
            add_result(result, rank, "bm25")

        ranked_results = sorted(
            fused_results.values(),
            key=lambda item: item["rrf_score"],
            reverse=True,
        )

        return ranked_results[:top_k]

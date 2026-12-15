
from uuid import UUID

from backend.evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
    hit_rate_at_k,
)
from sqlalchemy import select
from backend.core.models import Chunk


async def evaluate_retriever_detailed(
    session,
    retriever,
    test_queries: list[dict],
    top_k: int = 3,
) -> list[dict]:

    expected_ids = {
        UUID(str(chunk_id))
        for test_case in test_queries
        for chunk_id in test_case["relevant_chunk_ids"]
    }
    if expected_ids:
        result = await session.execute(
            select(Chunk.id).where(Chunk.id.in_(expected_ids))
        )
        existing_ids = {str(chunk_id) for chunk_id in result.scalars().all()}
        missing_ids = sorted(expected_ids - existing_ids)
        if missing_ids:
            raise ValueError(
                "Evaluation dataset references chunk IDs missing from the "
                f"database: {', '.join(missing_ids)}"
            )

    detailed_results = []

    # Find the semantic component, if one exists
    semantic_component = (
        retriever
        if hasattr(retriever, "embedder")
        else getattr(retriever, "semantic_retriever", None)
    )

    # Generate all query embeddings in one batch
    query_embeddings = None

    if semantic_component is not None:
        queries = [item["query"] for item in test_queries]

        query_embeddings = semantic_component.embedder.embed_batch(
            queries
        )

    # Process queries using their precomputed embeddings
    for index, test_case in enumerate(test_queries):

        query = test_case["query"]
        relevant_ids = test_case["relevant_chunk_ids"]

        retrieve_args = {
            "session": session,
            "query": query,
            "top_k": top_k,
        }

        if query_embeddings is not None:
            retrieve_args["query_embedding"] = query_embeddings[index]

        results = await retriever.retrieve(**retrieve_args)

        ranked_ids = [
            str(result["chunk_id"])
            for result in results
        ]

        hit_rate = hit_rate_at_k(
            ranked_results=ranked_ids,
            relevant_ids=relevant_ids,
            k=top_k,
        )

        query_result = {
            "query": query,
            "expected": relevant_ids,
            "retrieved": ranked_ids,
            "precision": precision_at_k(
                ranked_ids, relevant_ids, top_k
            ),
            "recall": recall_at_k(
                ranked_ids, relevant_ids, top_k
            ),
            "rr": reciprocal_rank(
                ranked_ids, relevant_ids
            ),
            "results": results,
            "hit_rate": hit_rate,
        }

        detailed_results.append(query_result)

    return detailed_results

import asyncio
import re
from time import perf_counter

from sqlalchemy import select

from backend.core.models import Chunk
from backend.evaluation.metrics import (
    hit_rate_at_k,
    precision_at_k,
    reciprocal_rank,
    recall_at_k,
)


def _normalize_evidence(value: str) -> str:
    return " ".join(re.findall(r"\w+", value.casefold()))


async def resolve_ground_truth(session, test_queries: list[dict]) -> list[dict]:
    """Map reviewed evidence passages to current chunks, failing with details."""
    chunks = (await session.execute(select(
        Chunk.document_id, Chunk.chunk_index, Chunk.id, Chunk.text
    ))).all()
    documents = {}
    for document_id, chunk_index, chunk_id, text in chunks:
        documents.setdefault(str(document_id), []).append(
            (chunk_index, str(chunk_id), _normalize_evidence(text))
        )
    searchable_documents = []
    for document_chunks in documents.values():
        document_chunks.sort(key=lambda item: item[0])
        parts, spans, offset = [], [], 0
        previous_index = None
        for chunk_index, chunk_id, text in document_chunks:
            if parts:
                separator = " " if chunk_index == previous_index + 1 else "\0"
                parts.append(separator)
                offset += len(separator)
            start = offset
            parts.append(text)
            offset += len(text)
            spans.append((start, offset, chunk_id))
            previous_index = chunk_index
        searchable_documents.append(("".join(parts), spans))
    resolved = []
    issues = []
    for test_case in test_queries:
        anchors = test_case.get("relevant_evidence", [])
        if not anchors:
            issues.append(f"{test_case['query']!r}: no reviewed evidence passages configured")
            continue
        relevant_ids = set()
        for evidence in anchors:
            needle = _normalize_evidence(evidence)
            matches = []
            if needle:
                for text, spans in searchable_documents:
                    start = 0
                    while (position := text.find(needle, start)) >= 0:
                        end = position + len(needle)
                        matching_ids = {
                            chunk_id
                            for span_start, span_end, chunk_id in spans
                            if span_start < end and span_end > position
                        }
                        matches.append(matching_ids)
                        start = position + 1
            if len(matches) == 0:
                issues.append(f"{test_case['query']!r}: evidence not found: {evidence!r}")
            elif len(matches) > 1:
                issues.append(
                    f"{test_case['query']!r}: ambiguous evidence matched multiple corpus locations ({len(matches)} matches): {evidence!r}"
                )
            else:
                relevant_ids.update(matches[0])
        if relevant_ids:
            resolved.append({**test_case, "relevant_chunk_ids": relevant_ids})
    if issues:
        raise ValueError("Ground-truth resolution failed:\n- " + "\n- ".join(issues))
    return resolved


async def evaluate_retriever_detailed(
    session,
    retriever,
    test_queries: list[dict],
    top_k: int = 3,
    query_embeddings: list[list[float]] | None = None,
) -> list[dict]:
    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")
    resolved_queries = await resolve_ground_truth(session, test_queries)
    semantic_component = (
        retriever if hasattr(retriever, "embedder")
        else getattr(retriever, "semantic_retriever", None)
    )
    if query_embeddings is None and semantic_component is not None:
        query_embeddings = await asyncio.to_thread(
            semantic_component.embedder.embed_batch,
            [item["query"] for item in resolved_queries],
        )

    detailed_results = []
    for index, test_case in enumerate(resolved_queries):
        started = perf_counter()
        try:
            kwargs = {
                "session": session,
                "query": test_case["query"],
                "top_k": top_k,
            }
            if query_embeddings is not None and semantic_component is not None:
                kwargs["query_embedding"] = query_embeddings[index]
            results = await retriever.retrieve(**kwargs)
            ranked_ids = [str(result["chunk_id"]) for result in results]
            relevant_ids = test_case["relevant_chunk_ids"]
            precision = precision_at_k(ranked_ids, relevant_ids, top_k)
            recall = recall_at_k(ranked_ids, relevant_ids, top_k)
            rr = reciprocal_rank(ranked_ids, relevant_ids)
            hit_rate = hit_rate_at_k(ranked_ids, relevant_ids, top_k)
            error = None
        except Exception as exc:
            results, ranked_ids = [], []
            precision = recall = rr = hit_rate = 0.0
            error = f"{type(exc).__name__}: {exc}"
        detailed_results.append({
            "query": test_case["query"],
            "expected": sorted(test_case["relevant_chunk_ids"]),
            "retrieved": ranked_ids,
            "precision": precision,
            "recall": recall,
            "rr": rr,
            "hit_rate": hit_rate,
            "latency_seconds": perf_counter() - started,
            "failed": error is not None or hit_rate == 0.0,
            "error": error,
            "results": results,
        })
    return detailed_results

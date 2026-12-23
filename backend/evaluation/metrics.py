"""IR metric conventions used by the benchmark.

Precision@K divides relevant retrieved items by requested K, including when
fewer than K results are returned. Recall@K divides by all reviewed relevant
chunks. RR uses the first relevant rank in the returned ranking; evaluation
requests K results, so it is RR@K there. MRR and Hit Rate@K are macro averages
over queries; Hit Rate@K is binary per query. These conventions are stable.
"""

def precision_at_k(
    ranked_ids: list[str],
    relevant_ids: set[str],
    k: int,
) -> float:
    """Fraction of the top-k retrieved chunks that are relevant."""
    if k <= 0:
        raise ValueError("k must be greater than zero.")

    top_k = ranked_ids[:k]
    relevant_retrieved = sum(
        1 for chunk_id in top_k
        if chunk_id in relevant_ids
    )

    return relevant_retrieved / k


def recall_at_k(
    ranked_ids: list[str],
    relevant_ids: set[str],
    k: int,
) -> float:
    """Fraction of all relevant chunks found in the top-k results."""
    if k <= 0:
        raise ValueError("k must be greater than zero.")

    if not relevant_ids:
        return 0.0

    top_k = ranked_ids[:k]
    relevant_retrieved = sum(
        1 for chunk_id in top_k
        if chunk_id in relevant_ids
    )

    return relevant_retrieved / len(relevant_ids)


def reciprocal_rank(
    ranked_ids: list[str],
    relevant_ids: set[str],
) -> float:
    """Reciprocal rank of the first relevant result; zero if none is found."""
    for rank, chunk_id in enumerate(ranked_ids, start=1):
        if chunk_id in relevant_ids:
            return 1 / rank

    return 0.0


def mean_reciprocal_rank(
    ranked_results: list[list[str]],
    relevant_sets: list[set[str]],
) -> float:
    """Average reciprocal rank across multiple queries."""
    if len(ranked_results) != len(relevant_sets):
        raise ValueError(
            "Each query must have a corresponding relevant-ID set."
        )

    if not ranked_results:
        return 0.0

    scores = [
        reciprocal_rank(results, relevant)
        for results, relevant in zip(ranked_results, relevant_sets)
    ]

    return sum(scores) / len(scores)

def hit_rate_at_k(
    ranked_results: list[str],
    relevant_ids: set[str],
    k: int,
) -> float:

    if k <= 0:
        raise ValueError("k must be greater than 0")

    top_k = ranked_results[:k]

    return float(
        any(chunk_id in relevant_ids for chunk_id in top_k)
    )

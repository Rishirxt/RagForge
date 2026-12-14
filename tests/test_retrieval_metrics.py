from backend.evaluation.metrics import (
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
    mean_reciprocal_rank,
)


def main():
    ranked_ids = ["chunk-x", "chunk-b", "chunk-a"]
    relevant_ids = {"chunk-a", "chunk-b", "chunk-c"}

    precision = precision_at_k(ranked_ids, relevant_ids, k=3)
    recall = recall_at_k(ranked_ids, relevant_ids, k=3)
    rr = reciprocal_rank(ranked_ids, relevant_ids)

    mrr = mean_reciprocal_rank(
        ranked_results=[
            ["chunk-x", "chunk-a"],
            ["chunk-b", "chunk-y"],
        ],
        relevant_sets=[
            {"chunk-a"},
            {"chunk-b"},
        ],
    )

    print(f"Precision@3: {precision:.4f}")  # 0.6667
    print(f"Recall@3:    {recall:.4f}")     # 0.6667
    print(f"RR:          {rr:.4f}")         # 0.5000
    print(f"MRR:         {mrr:.4f}")        # 0.7500

    assert precision == 2 / 3
    assert recall == 2 / 3
    assert rr == 0.5
    assert mrr == 0.75

    print("\nAll metric tests passed!")


if __name__ == "__main__":
    main()
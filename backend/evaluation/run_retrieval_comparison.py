
import asyncio
import time

from backend.core.database import AsyncSessionLocal
from backend.evaluation.dataset import EVALUATION_DATASET
from backend.evaluation.retrieval_evaluator import (
    evaluate_retriever_detailed,
)

from backend.retrieval.retriever import SemanticRetriever
from backend.retrieval.bm25_retriever import BM25Retriever
from backend.retrieval.hybrid_retriever import HybridRetriever


async def main():

    retrievers = {
        "SEMANTIC": SemanticRetriever(),
        "BM25": BM25Retriever(),
        "HYBRID": HybridRetriever(),
    }

    async with AsyncSessionLocal() as session:

        print("\nRETRIEVAL COMPARISON + PERFORMANCE")
        print("-" * 110)

        print(
            f"{'Retriever':<12}"
            f"{'Precision@3':<14}"
            f"{'Recall@3':<12}"
            f"{'MRR':<10}"
            f"{'Hit Rate@3':<14}"
            f"{'Time (s)':<14}"
            f"{'Avg (ms)':<12}"
        )

        for name, retriever in retrievers.items():

            # Start timer
            start_time = time.perf_counter()

            results = await evaluate_retriever_detailed(
                session=session,
                retriever=retriever,
                test_queries=EVALUATION_DATASET,
                top_k=3,
            )

            # Stop timer
            elapsed_time = time.perf_counter() - start_time

            count = len(results)

            if count == 0:
                print(f"{name:<12} No evaluation results")
                continue

            precision = sum(r["precision"] for r in results) / count
            recall = sum(r["recall"] for r in results) / count
            mrr = sum(r["rr"] for r in results) / count
            hit_rate = sum(r["hit_rate"] for r in results) / count

            avg_time_ms = (elapsed_time / count) * 1000

            print(
                f"{name:<12}"
                f"{precision:<14.4f}"
                f"{recall:<12.4f}"
                f"{mrr:<10.4f}"
                f"{hit_rate:<14.4f}"
                f"{elapsed_time:<14.4f}"
                f"{avg_time_ms:<12.2f}"
            )

            failed = [
                r for r in results
                if r["hit_rate"] == 0
            ]

            if failed:
                print(f"\nQueries with no relevant result for {name}:")
                for item in failed:
                    print(f"- {item['query']}")

        print("-" * 110)
        print(f"Queries evaluated: {len(EVALUATION_DATASET)}")


if __name__ == "__main__":
    asyncio.run(main())

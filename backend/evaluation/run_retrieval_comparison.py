
import asyncio
import argparse
from statistics import mean, stdev
import time

from backend.core.database import AsyncSessionLocal
from backend.evaluation.dataset import EVALUATION_DATASET
from backend.evaluation.retrieval_evaluator import (
    evaluate_retriever_detailed,
)

from backend.retrieval.retriever import SemanticRetriever
from backend.retrieval.bm25_retriever import BM25Retriever
from backend.retrieval.hybrid_retriever import HybridRetriever


async def main(warmups: int = 1, repetitions: int = 5):
    if warmups < 0:
        raise ValueError("warmups cannot be negative")
    if repetitions <= 0:
        raise ValueError("repetitions must be greater than zero")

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
            f"{'Mean (s)':<12}"
            f"{'Std (ms)':<12}"
            f"{'Avg (ms)':<12}"
        )

        for name, retriever in retrievers.items():
            for _ in range(warmups):
                await evaluate_retriever_detailed(
                    session=session,
                    retriever=retriever,
                    test_queries=EVALUATION_DATASET,
                    top_k=3,
                )

            durations = []
            measurements = []
            for _ in range(repetitions):
                start_time = time.perf_counter()
                results = await evaluate_retriever_detailed(
                    session=session,
                    retriever=retriever,
                    test_queries=EVALUATION_DATASET,
                    top_k=3,
                )
                durations.append(time.perf_counter() - start_time)
                measurements.append(results)

            results = measurements[-1]
            count = len(results)

            if count == 0:
                print(f"{name:<12} No evaluation results")
                continue

            precision = mean(
                mean(item["precision"] for item in run)
                for run in measurements
            )
            recall = mean(
                mean(item["recall"] for item in run)
                for run in measurements
            )
            mrr = mean(
                mean(item["rr"] for item in run)
                for run in measurements
            )
            hit_rate = mean(
                mean(item["hit_rate"] for item in run)
                for run in measurements
            )
            mean_duration = mean(durations)
            duration_std_ms = stdev(durations) * 1000 if len(durations) > 1 else 0.0
            avg_time_ms = (mean_duration / count) * 1000

            print(
                f"{name:<12}"
                f"{precision:<14.4f}"
                f"{recall:<12.4f}"
                f"{mrr:<10.4f}"
                f"{hit_rate:<14.4f}"
                f"{mean_duration:<12.4f}"
                f"{duration_std_ms:<12.2f}"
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
    parser = argparse.ArgumentParser()
    parser.add_argument("--warmups", type=int, default=1)
    parser.add_argument("--repetitions", type=int, default=5)
    arguments = parser.parse_args()
    asyncio.run(main(arguments.warmups, arguments.repetitions))

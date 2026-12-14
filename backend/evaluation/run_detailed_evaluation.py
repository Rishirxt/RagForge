import asyncio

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

        for name, retriever in retrievers.items():

            print("\n" + "=" * 90)
            print(f"{name} RETRIEVAL RESULTS")
            print("=" * 90)

            detailed_results = await evaluate_retriever_detailed(
                session=session,
                retriever=retriever,
                test_queries=EVALUATION_DATASET,
                top_k=3,
            )

            for item in detailed_results:

                print("\nQUERY:", item["query"])
                print("Expected:", sorted(item["expected"]))

                for rank, result in enumerate(
                    item["results"], start=1
                ):

                    chunk_id = str(result["chunk_index"])

                    status = (
                        "RELEVANT"
                        if chunk_id in item["expected"]
                        else "NOT RELEVANT"
                    )

                    print(
                        f"\nRank {rank} | "
                        f"Chunk {chunk_id} | {status}"
                    )

                    print("Text:", result["text"])

                print(
                    f"\nPrecision@3: {item['precision']:.4f}"
                    f" | Recall@3: {item['recall']:.4f}"
                    f" | RR: {item['rr']:.4f}"
                )

                print("-" * 90)


if __name__ == "__main__":
    asyncio.run(main())
import asyncio

from backend.core.database import AsyncSessionLocal
from backend.retrieval.hybrid_retriever import HybridRetriever


async def main():

    retriever = HybridRetriever()

    queries = [
        "What authentication requirements apply to employees accessing internal systems?",
        "When are employee performance reviews conducted?",
        "How can employees contact the People Operations team about benefits?",
    ]

    async with AsyncSessionLocal() as session:

        for query in queries:

            print("\n" + "=" * 90)
            print("QUERY:", query)
            print("=" * 90)

            results = await retriever.retrieve(
                session=session,
                query=query,
                top_k=3,
            )

            for rank, result in enumerate(results, start=1):

                print(f"\nRank: {rank}")
                print(f"Chunk: {result['chunk_index']}")
                print(f"RRF Score: {result['rrf_score']:.6f}")
                print(f"Vector Rank: {result['vector_rank']}")
                print(f"BM25 Rank: {result['bm25_rank']}")
                print(f"Vector Distance: {result['vector_distance']}")
                print(f"BM25 Score: {result['bm25_score']}")
                print("Text:", result["text"][:400])


if __name__ == "__main__":
    asyncio.run(main())
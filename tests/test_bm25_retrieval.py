import asyncio

from backend.core.database import AsyncSessionLocal
from backend.retrieval.bm25_retriever import BM25Retriever


async def main():

    retriever = BM25Retriever()

    queries = [
        "What authentication requirements apply to employees accessing internal systems?",
        "When are employee performance reviews conducted?",
        "How can employees contact the People Operations team about benefits?",
    ]

    async with AsyncSessionLocal() as session:

        for query in queries:

            print("\n" + "=" * 80)
            print("QUERY:", query)
            print("=" * 80)

            results = await retriever.retrieve(
                session=session,
                query=query,
                top_k=3,
            )

            for rank, result in enumerate(results, start=1):

                print(f"\nRank: {rank}")
                print(f"Chunk: {result['chunk_index']}")
                print(f"BM25 Score: {result['score']:.4f}")
                print("Text:", result["text"][:400])


if __name__ == "__main__":
    asyncio.run(main())
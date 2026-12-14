import asyncio

from backend.core.database import AsyncSessionLocal
from backend.retrieval.bm25_retriever import BM25Retriever


async def main():

    retriever = BM25Retriever()

    async with AsyncSessionLocal() as session:

        results = await retriever.retrieve(
            session=session,
            query="employee handbook policies and information",
            top_k=25,
        )

        for result in sorted(results, key=lambda x: x["chunk_index"]):

            print("\n" + "=" * 80)
            print(f"CHUNK INDEX: {result['chunk_index']}")
            print("=" * 80)
            print(result["text"])


if __name__ == "__main__":
    asyncio.run(main())
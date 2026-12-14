
import asyncio

from backend.core.database import AsyncSessionLocal
from backend.retrieval.retriever import SemanticRetriever


async def main():

    retriever = SemanticRetriever()

    query = "What are the main concepts discussed in this document?"

    async with AsyncSessionLocal() as session:

        results = await retriever.retrieve(
            session=session,
            query=query,
            top_k=5
        )

        print("\nUSER QUERY:")
        print(query)

        print("\nRETRIEVED CHUNKS:")

        for result in results:
            print("\n" + "=" * 60)
            print("Chunk index:", result["chunk_index"])
            print("Cosine distance:", round(result["distance"], 4))
            print("Text:", result["text"][:500])


if __name__ == "__main__":
    asyncio.run(main())

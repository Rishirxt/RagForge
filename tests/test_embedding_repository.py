
import asyncio

from sqlalchemy import select

from backend.core.database import AsyncSessionLocal
from backend.core.models import Chunk
from backend.embeddings.embedder import EmbeddingGenerator
from backend.embeddings.repository import EmbeddingRepository


async def main():

    generator = EmbeddingGenerator()

    async with AsyncSessionLocal() as session:

        # 1. Fetch chunks that don't have embeddings yet
        result = await session.execute(
            select(Chunk)
            .where(Chunk.embedding.is_(None))
            .order_by(Chunk.document_id, Chunk.chunk_index)
        )

        chunks = list(result.scalars().all())

        if not chunks:
            print("No chunks need embeddings.")
            return

        print(f"Chunks to embed: {len(chunks)}")

        # 2. Extract chunk text
        texts = [chunk.text for chunk in chunks]

        # 3. Generate embeddings
        embeddings = generator.embed_batch(texts)

        print(f"Embeddings generated: {len(embeddings)}")

        # 4. Save embeddings
        await EmbeddingRepository.save_embeddings(
            session,
            chunks,
            embeddings
        )

        print("Embeddings successfully saved!")


if __name__ == "__main__":
    asyncio.run(main())

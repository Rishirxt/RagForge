
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.models import Chunk


class EmbeddingRepository:

    @staticmethod
    async def save_embeddings(
        session: AsyncSession,
        chunks: list[Chunk],
        embeddings: list[list[float]]
    ) -> None:

        if len(chunks) != len(embeddings):
            raise ValueError(
                "Number of chunks must match number of embeddings"
            )

        for chunk, embedding in zip(chunks, embeddings):
            if len(embedding) != 384:
                raise ValueError(
                    f"Expected 384 dimensions, got {len(embedding)}"
                )

            chunk.embedding = embedding

        await session.commit()

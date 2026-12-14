
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.models import Chunk


class RetrievalRepository:

    @staticmethod
    async def search(
        session: AsyncSession,
        query_embedding: list[float],
        top_k: int = 5,
        document_id: UUID | None = None,
    ) -> list[tuple[Chunk, float]]:
        distance = Chunk.embedding.cosine_distance(query_embedding).label("distance")
        statement = (
            select(Chunk, distance)
            .where(Chunk.embedding.is_not(None))
            .order_by(distance)
            .limit(top_k)
        )

        if document_id is not None:
            statement = statement.where(Chunk.document_id == document_id)

        result = await session.execute(statement)
        return list(result.all())


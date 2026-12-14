from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.models import Chunk
from backend.chunking.chunker import TextChunk


class ChunkRepository:

    @staticmethod
    async def replace_chunks(
        session: AsyncSession,
        document_id: UUID,
        chunks: list[TextChunk]
    ) -> list[Chunk]:

        indices = [chunk.index for chunk in chunks]

        if len(indices) != len(set(indices)):
            raise ValueError("Duplicate chunk indices detected")

        existing_result = await session.execute(
            select(Chunk).where(
                Chunk.document_id == document_id
            )
        )
        existing_chunks = list(existing_result.scalars().all())

        for existing_chunk in existing_chunks:
            await session.delete(existing_chunk)

        await session.flush()

        new_chunks = []

        for chunk in chunks:
            db_chunk = Chunk(
                document_id=document_id,
                chunk_index=chunk.index,
                text=chunk.text,
                token_count=chunk.token_count,
                metadata_=chunk.metadata
            )
            session.add(db_chunk)
            new_chunks.append(db_chunk)

        await session.flush()

        return new_chunks

    @staticmethod
    async def save_chunks(
        session: AsyncSession,
        document_id: UUID,
        chunks: list[TextChunk]
    ) -> list[Chunk]:

        existing_result = await session.execute(
            select(Chunk).where(
                Chunk.document_id == document_id
            ).order_by(Chunk.chunk_index)
        )

        existing_chunks = list(existing_result.scalars().all())

        if existing_chunks and len(existing_chunks) == len(chunks):
            if all(
                db_chunk.chunk_index == chunk.index
                and db_chunk.text == chunk.text
                for db_chunk, chunk in zip(existing_chunks, chunks)
            ):
                return existing_chunks

        for existing_chunk in existing_chunks:
            await session.delete(existing_chunk)

        await session.flush()

        db_chunks = []

        for chunk in chunks:

            db_chunk = Chunk(
                document_id=document_id,
                chunk_index=chunk.index,
                text=chunk.text,
                token_count=chunk.token_count,
                metadata_=chunk.metadata
            )

            session.add(db_chunk)
            db_chunks.append(db_chunk)

        await session.commit()

        return db_chunks
    @staticmethod
    async def update_token_counts(
        session: AsyncSession,
        chunks: list[Chunk],
        token_counts: list[int]
    ) -> None:

        for chunk, token_count in zip(chunks, token_counts):
            chunk.token_count = token_count

        await session.commit()
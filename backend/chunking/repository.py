from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.models import Chunk
from backend.chunking.chunker import TextChunk
from backend.retrieval.bm25_retriever import BM25Retriever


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

        ids_by_text = ChunkRepository._existing_ids_by_text(existing_chunks)
        embeddings_by_id = {
            existing_chunk.id: getattr(existing_chunk, "embedding", None)
            for existing_chunk in existing_chunks
        }

        new_chunks = []

        for chunk in chunks:
            chunk_id = ChunkRepository._take_matching_id(
                chunk.text,
                ids_by_text,
            )
            db_chunk = Chunk(
                id=chunk_id,
                document_id=document_id,
                chunk_index=chunk.index,
                text=chunk.text,
                token_count=chunk.token_count,
                metadata_=chunk.metadata
            )
            # An identical text chunk retains a valid embedding when its ID is
            # preserved. Changed text receives a new ID and no stale vector.
            db_chunk.embedding = embeddings_by_id.get(chunk_id)
            session.add(db_chunk)
            new_chunks.append(db_chunk)

        await session.flush()
        BM25Retriever.invalidate(document_id)

        return new_chunks

    @staticmethod
    def _existing_ids_by_text(existing_chunks: list[Chunk]) -> dict[str, list[UUID]]:
        ids_by_text: dict[str, list[UUID]] = {}
        for existing_chunk in existing_chunks:
            ids_by_text.setdefault(existing_chunk.text, []).append(
                existing_chunk.id
            )
        return ids_by_text

    @staticmethod
    def _take_matching_id(
        text: str,
        ids_by_text: dict[str, list[UUID]],
    ) -> UUID:
        matching_ids = ids_by_text.get(text)
        return matching_ids.pop(0) if matching_ids else uuid4()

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

        ids_by_text = ChunkRepository._existing_ids_by_text(existing_chunks)
        embeddings_by_id = {
            existing_chunk.id: getattr(existing_chunk, "embedding", None)
            for existing_chunk in existing_chunks
        }

        db_chunks = []

        for chunk in chunks:
            chunk_id = ChunkRepository._take_matching_id(
                chunk.text,
                ids_by_text,
            )
            db_chunk = Chunk(
                id=chunk_id,
                document_id=document_id,
                chunk_index=chunk.index,
                text=chunk.text,
                token_count=chunk.token_count,
                metadata_=chunk.metadata
            )
            db_chunk.embedding = embeddings_by_id.get(chunk_id)

            session.add(db_chunk)
            db_chunks.append(db_chunk)

        await session.commit()
        BM25Retriever.invalidate(document_id)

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

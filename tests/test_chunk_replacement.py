
import asyncio

from sqlalchemy import select

from backend.core.database import AsyncSessionLocal
from backend.core.models import Document

from backend.ingestion.pdf_loader import PDFLoader
from backend.chunking.boundary_chunker import BoundaryAwareChunker
from backend.chunking.repository import ChunkRepository
from backend.chunking.tokenizer import TokenCounter

from backend.embeddings.embedder import EmbeddingGenerator


async def main():

    print("\nSTEP 1: Loading PDF")

    document = PDFLoader().load("data/raw/document.pdf")

    print("Document:", document.title)
    print("Checksum:", document.checksum)

    print("\nSTEP 2: Generating boundary-aware chunks")

    chunker = BoundaryAwareChunker(
        chunk_size=500,
        overlap=50
    )

    chunks = chunker.chunk(document.text)

    print("Generated chunks:", len(chunks))

    print("\nSTEP 3: Calculating token counts")

    token_counter = TokenCounter()

    token_counts = [
        token_counter.count(chunk.text)
        for chunk in chunks
    ]

    for chunk, token_count in zip(chunks, token_counts):
        chunk.token_count = token_count

    print("Token counts calculated:", len(token_counts))

    print("\nSTEP 4: Generating embeddings")

    embedder = EmbeddingGenerator()

    embeddings = embedder.embed_batch(
        [chunk.text for chunk in chunks]
    )

    print("Embeddings generated:", len(embeddings))

    # Validate before touching the database
    assert len(chunks) == len(token_counts) == len(embeddings)

    assert all(len(embedding) == 384 for embedding in embeddings)

    print("\nSTEP 5: Replacing database chunks")

    async with AsyncSessionLocal() as session:

        try:
            # Find the existing document using its checksum
            result = await session.execute(
                select(Document).where(
                    Document.checksum == document.checksum
                )
            )

            db_document = result.scalar_one_or_none()

            if db_document is None:
                raise ValueError("Document not found in database")

            # Replace old chunks within this transaction
            new_chunks = await ChunkRepository.replace_chunks(
                session=session,
                document_id=db_document.id,
                chunks=chunks
            )

            # Attach the newly generated embeddings
            for db_chunk, embedding in zip(new_chunks, embeddings):
                db_chunk.embedding = embedding

            # Commit the complete replacement
            await session.commit()

            print("Database replacement committed!")

        except Exception:
            await session.rollback()
            raise

    print("\nSTEP 6: Final summary")

    print("Document:", document.title)
    print("Chunks:", len(chunks))
    print("Token counts:", len(token_counts))
    print("Embeddings:", len(embeddings))
    print("Vector dimensions:", len(embeddings[0]))

    print("\nChunk replacement completed successfully!")


if __name__ == "__main__":
    asyncio.run(main())

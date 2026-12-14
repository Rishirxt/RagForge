import asyncio

from backend.core.database import AsyncSessionLocal
from backend.ingestion.pdf_loader import PDFLoader
from backend.ingestion.repository import DocumentRepository
from backend.chunking.chunker import FixedSizeChunker
from backend.chunking.repository import ChunkRepository
from backend.chunking.tokenizer import TokenCounter


async def test_chunk_repository():

    loader = PDFLoader()

    document = loader.load(
        "data/raw/document.pdf"
    )

    async with AsyncSessionLocal() as session:

        saved_document = await DocumentRepository.save(
            session,
            document
        )

        chunker = FixedSizeChunker(
            chunk_size=500,
            overlap=50
        )

        chunks = chunker.chunk(
            document.text
        )

        saved_chunks = await ChunkRepository.save_chunks(
            session,
            saved_document.id,
            chunks
        )

        token_counter = TokenCounter()

        token_counts = [
            token_counter.count(chunk.text)
            for chunk in chunks
        ]

        await ChunkRepository.update_token_counts(
            session,
            saved_chunks,
            token_counts
        )

        print("\nDocument ID:", saved_document.id)
        print("Chunks:", len(saved_chunks))

        for chunk, token_count in zip(
            saved_chunks[:5],
            token_counts[:5]
        ):
            print(f"\nChunk {chunk.chunk_index}")
            print("Characters:", len(chunk.text))
            print("Tokens:", token_count)

        assert len(saved_chunks) == len(chunks)
        assert all(count > 0 for count in token_counts)


if __name__ == "__main__":
    asyncio.run(test_chunk_repository())
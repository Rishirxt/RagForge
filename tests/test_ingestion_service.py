import asyncio
import tempfile
from types import SimpleNamespace
import unittest
from uuid import uuid4
from pathlib import Path
from unittest.mock import patch

from backend.chunking.chunker import TextChunk
from backend.embeddings.repository import EmbeddingRepository
from backend.ingestion.repository import DocumentRepository
from backend.chunking.repository import ChunkRepository
from backend.ingestion.service import IngestionService


class FakeTransaction:
    def __init__(self, session):
        self.session = session

    async def __aenter__(self):
        self.session.active = True

    async def __aexit__(self, exc_type, exc, traceback):
        self.session.active = False
        self.session.committed = exc_type is None
        self.session.rolled_back = exc_type is not None


class FakeSession:
    def __init__(self):
        self.active = False
        self.committed = False
        self.rolled_back = False

    def begin(self):
        return FakeTransaction(self)


class FakeChunker:
    def chunk(self, text):
        return [TextChunk(index=0, text=text)]


class FakeTokenCounter:
    def count(self, text):
        return len(text.split())


class FakeEmbedder:
    def embed_batch(self, texts):
        return [[0.0] * 384 for _ in texts]


class IngestionServiceTests(unittest.TestCase):
    def make_source(self):
        temporary_directory = tempfile.TemporaryDirectory()
        self.addCleanup(temporary_directory.cleanup)
        source = Path(temporary_directory.name) / "sample.txt"
        source.write_text("A small ingestion fixture.", encoding="utf-8")
        return source

    def make_service(self):
        return IngestionService(
            chunker=FakeChunker(),
            token_counter=FakeTokenCounter(),
            embedder=FakeEmbedder(),
        )

    def test_existing_document_chunks_are_replaced_with_page_metadata(self):
        source = self.make_source()
        session = FakeSession()
        saved_document = SimpleNamespace(id=uuid4())

        async def get_document(session, checksum):
            return saved_document

        async def save_document(session, document):
            self.fail("Existing document should not be recreated")

        async def save_chunks(session, document_id, chunks):
            self.assertEqual(document_id, saved_document.id)
            self.assertTrue(all(
                "page_number" not in chunk.metadata
                for chunk in chunks
            ))
            return [SimpleNamespace()]

        async def save_embeddings(session, chunks, embeddings):
            return None

        service = self.make_service()
        service.pdf_loader = SimpleNamespace(
            load=lambda file_path: SimpleNamespace(
                title="sample",
                source=file_path,
                file_type="pdf",
                checksum="fixture-checksum",
                text="Page text",
                metadata={},
                pages=[{"page_number": 3, "text": "Page text"}],
            )
        )

        async def capture_chunks(session, document_id, chunks):
            self.assertEqual(chunks[0].metadata["page_number"], 3)
            return [SimpleNamespace()]

        with (
            patch.object(
                DocumentRepository,
                "get_by_checksum",
                new=staticmethod(get_document),
            ),
            patch.object(
                DocumentRepository,
                "save",
                new=staticmethod(save_document),
            ),
            patch.object(
                ChunkRepository,
                "replace_chunks",
                new=staticmethod(capture_chunks),
            ),
            patch.object(
                EmbeddingRepository,
                "save_embeddings",
                new=staticmethod(save_embeddings),
            ),
        ):
            source = source.with_suffix(".pdf")
            source.write_text("ignored", encoding="utf-8")
            result = asyncio.run(service.ingest(str(source), session))

        self.assertIs(result, saved_document)

    def test_persists_document_chunks_and_embeddings_in_one_transaction(self):
        source = self.make_source()
        session = FakeSession()
        saved_document = SimpleNamespace(id=uuid4())
        database_chunk = SimpleNamespace()
        operations = []

        async def get_document(session, checksum):
            self.assertTrue(session.active)
            operations.append("lookup")
            return None

        async def save_document(session, document):
            self.assertTrue(session.active)
            operations.append("document")
            return saved_document

        async def save_chunks(session, document_id, chunks):
            self.assertTrue(session.active)
            self.assertEqual(chunks[0].token_count, 4)
            operations.append("chunks")
            return [database_chunk]

        async def save_embeddings(session, chunks, embeddings):
            self.assertTrue(session.active)
            self.assertEqual(chunks, [database_chunk])
            self.assertEqual(len(embeddings[0]), 384)
            operations.append("embeddings")

        with (
            patch.object(
                DocumentRepository,
                "get_by_checksum",
                new=staticmethod(get_document),
            ),
            patch.object(
                DocumentRepository,
                "save",
                new=staticmethod(save_document),
            ),
            patch.object(
                ChunkRepository,
                "replace_chunks",
                new=staticmethod(save_chunks),
            ),
            patch.object(
                EmbeddingRepository,
                "save_embeddings",
                new=staticmethod(save_embeddings),
            ),
        ):
            result = asyncio.run(
                self.make_service().ingest(str(source), session)
            )

        self.assertIs(result, saved_document)
        self.assertEqual(
            operations,
            ["lookup", "document", "chunks", "embeddings"],
        )
        self.assertTrue(session.committed)
        self.assertFalse(session.rolled_back)

    def test_rolls_back_if_embedding_persistence_fails(self):
        source = self.make_source()
        session = FakeSession()
        saved_document = SimpleNamespace(id=uuid4())

        async def get_document(session, checksum):
            return None

        async def save_document(session, document):
            return saved_document

        async def save_chunks(session, document_id, chunks):
            return [SimpleNamespace()]

        async def fail_to_save_embeddings(session, chunks, embeddings):
            raise RuntimeError("embedding persistence failed")

        with (
            patch.object(
                DocumentRepository,
                "get_by_checksum",
                new=staticmethod(get_document),
            ),
            patch.object(
                DocumentRepository,
                "save",
                new=staticmethod(save_document),
            ),
            patch.object(
                ChunkRepository,
                "replace_chunks",
                new=staticmethod(save_chunks),
            ),
            patch.object(
                EmbeddingRepository,
                "save_embeddings",
                new=staticmethod(fail_to_save_embeddings),
            ),
        ):
            with self.assertRaisesRegex(
                RuntimeError,
                "embedding persistence failed",
            ):
                asyncio.run(
                    self.make_service().ingest(str(source), session)
                )

        self.assertFalse(session.committed)
        self.assertTrue(session.rolled_back)


if __name__ == "__main__":
    unittest.main()
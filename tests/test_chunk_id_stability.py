import asyncio
import unittest
from types import SimpleNamespace
from uuid import uuid4

from backend.chunking.chunker import TextChunk
from backend.chunking.repository import ChunkRepository


class ChunkIdStabilityTests(unittest.TestCase):
    def test_replacement_preserves_id_for_unchanged_passage(self):
        document_id = uuid4()
        chunk_id = uuid4()
        existing_chunk = SimpleNamespace(
            id=chunk_id,
            text="unchanged passage",
        )

        class FakeResult:
            def scalars(self):
                return self

            def all(self):
                return [existing_chunk]

        class FakeSession:
            def __init__(self):
                self.added = []

            async def execute(self, statement):
                return FakeResult()

            async def delete(self, instance):
                pass

            async def flush(self):
                pass

            def add(self, instance):
                self.added.append(instance)

        session = FakeSession()
        chunks = [TextChunk(index=4, text="unchanged passage")]
        replaced = asyncio.run(
            ChunkRepository.replace_chunks(session, document_id, chunks)
        )

        self.assertEqual(replaced[0].id, chunk_id)
        self.assertEqual(session.added, replaced)


if __name__ == "__main__":
    unittest.main()
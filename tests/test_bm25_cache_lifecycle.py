import unittest
from uuid import uuid4
from unittest.mock import patch

from backend.chunking.repository import ChunkRepository
from backend.retrieval.bm25_retriever import BM25Retriever


class BM25CacheLifecycleTests(unittest.TestCase):
    def setUp(self):
        BM25Retriever.invalidate()

    def tearDown(self):
        BM25Retriever.invalidate()

    def test_retriever_instances_share_cached_indexes(self):
        first = BM25Retriever()
        second = BM25Retriever()
        first._index_cache[None] = ([{"chunk_id": "a"}], None)

        self.assertIn(None, second._index_cache)

    def test_document_invalidation_also_clears_global_index(self):
        document_id = uuid4()
        BM25Retriever._index_cache[document_id] = ([], None)
        BM25Retriever._index_cache[None] = ([], None)

        BM25Retriever.invalidate(document_id)

        self.assertNotIn(document_id, BM25Retriever._index_cache)
        self.assertNotIn(None, BM25Retriever._index_cache)

    def test_chunk_replacement_invalidates_after_flush(self):
        document_id = uuid4()

        class FakeResult:
            @staticmethod
            def scalars():
                return FakeResult()

            @staticmethod
            def all():
                return []

        class FakeSession:
            async def execute(self, statement):
                return FakeResult()

            async def flush(self):
                pass

            async def delete(self, instance):
                pass

            def add(self, instance):
                pass

        with patch.object(BM25Retriever, "invalidate") as invalidate:
            import asyncio

            asyncio.run(
                ChunkRepository.replace_chunks(
                    FakeSession(),
                    document_id,
                    [],
                )
            )

        invalidate.assert_called_once_with(document_id)


if __name__ == "__main__":
    unittest.main()
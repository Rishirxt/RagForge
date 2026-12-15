import unittest
from unittest.mock import patch

from backend.embeddings.embedder import get_shared_embedding_generator
from backend.retrieval.hybrid_retriever import HybridRetriever
from backend.retrieval.retriever import SemanticRetriever


class EmbeddingSharingTests(unittest.TestCase):
    def tearDown(self):
        get_shared_embedding_generator.cache_clear()

    def test_default_model_instance_is_shared(self):
        get_shared_embedding_generator.cache_clear()
        with patch(
            "backend.embeddings.embedder.EmbeddingGenerator"
        ) as generator:
            first = get_shared_embedding_generator()
            second = get_shared_embedding_generator()

        self.assertIs(first, second)
        generator.assert_called_once_with(
            "sentence-transformers/all-MiniLM-L6-v2"
        )

    def test_retrievers_share_the_default_embedder(self):
        get_shared_embedding_generator.cache_clear()
        with patch(
            "backend.embeddings.embedder.EmbeddingGenerator"
        ) as generator:
            semantic = SemanticRetriever()
            hybrid = HybridRetriever()

        self.assertIs(semantic.embedder, hybrid.semantic_retriever.embedder)
        generator.assert_called_once_with(
            "sentence-transformers/all-MiniLM-L6-v2"
        )


if __name__ == "__main__":
    unittest.main()

from backend.embeddings.embedder import EmbeddingGenerator


def main():
    generator = EmbeddingGenerator()

    text = "Machine learning enables computers to learn from data."

    embedding = generator.embed_text(text)

    print("Embedding dimensions:", len(embedding))
    print("First 10 values:", embedding[:10])

    assert len(embedding) == 384

    print("\nEmbedding test passed!")


if __name__ == "__main__":
    main()

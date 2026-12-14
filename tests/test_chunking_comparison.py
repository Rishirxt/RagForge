
import numpy as np

from backend.ingestion.pdf_loader import PDFLoader
from backend.chunking.chunker import FixedSizeChunker
from backend.chunking.boundary_chunker import BoundaryAwareChunker
from backend.embeddings.embedder import EmbeddingGenerator


QUERIES = [
    "What authentication requirements apply to employees?",
    "When are employee performance reviews conducted?",
    "How can employees contact the People Operations team about benefits?"
]


def retrieve(query, chunks, embeddings, generator):

    query_embedding = np.array(
        generator.embed_text(query)
    )

    chunk_embeddings = np.array(embeddings)

    similarities = np.dot(
        chunk_embeddings,
        query_embedding
    )

    top_indices = np.argsort(similarities)[::-1][:3]

    return [
        (chunks[i], float(similarities[i]))
        for i in top_indices
    ]


def main():

    document = PDFLoader().load("data/raw/document.pdf")

    fixed_chunks = FixedSizeChunker(
        chunk_size=500,
        overlap=50
    ).chunk(document.text)

    boundary_chunks = BoundaryAwareChunker(
        chunk_size=500,
        overlap=50
    ).chunk(document.text)

    generator = EmbeddingGenerator()

    for name, chunks in [
        ("Fixed-size", fixed_chunks),
        ("Boundary-aware", boundary_chunks)
    ]:

        print("\n" + "=" * 70)
        print(f"STRATEGY: {name}")
        print("Total chunks:", len(chunks))
        print("=" * 70)

        embeddings = generator.embed_batch(
            [chunk.text for chunk in chunks]
        )

        for query in QUERIES:

            results = retrieve(
                query,
                chunks,
                embeddings,
                generator
            )

            print("\nQUERY:", query)

            for rank, (chunk, similarity) in enumerate(
                results, start=1
            ):
                print(
                    f"Rank {rank} | "
                    f"Chunk {chunk.index} | "
                    f"Similarity: {similarity:.4f}"
                )
                print(chunk.text[:250].replace("\n", " "))


if __name__ == "__main__":
    main()

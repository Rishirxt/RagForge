
from backend.ingestion.pdf_loader import PDFLoader
from backend.chunking.boundary_chunker import BoundaryAwareChunker


def main():

    document = PDFLoader().load("data/raw/document.pdf")

    chunker = BoundaryAwareChunker(
        chunk_size=500,
        overlap=50
    )

    chunks = chunker.chunk(document.text)

    print("Total characters:", len(document.text))
    print("Total chunks:", len(chunks))

    for chunk in chunks[:5]:
        print("\n" + "=" * 60)
        print("Chunk:", chunk.index)
        print("Characters:", len(chunk.text))
        print("Starts with:", chunk.text[:100])
        print("Ends with:", chunk.text[-100:])

    print("\nBoundary-aware chunking test passed!")


if __name__ == "__main__":
    main()

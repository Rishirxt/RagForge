from backend.ingestion.pdf_loader import PDFLoader
from backend.chunking.chunker import FixedSizeChunker
from backend.chunking.tokenizer import TokenCounter


def test_pdf_chunking():
    loader = PDFLoader()
    document = loader.load("data/raw/document.pdf")
    chunker = FixedSizeChunker(
        chunk_size=500,
        overlap=50
    )
    chunks = chunker.chunk(document.text)

    print("\nDocument characters:", len(document.text))
    print("Number of chunks:", len(chunks))

    for chunk in chunks[:3]:
        print(f"\n--- Chunk {chunk.index} ---")
        print(chunk.text)

    assert chunks
    assert all(chunk.text for chunk in chunks)

    token_counter = TokenCounter()
    for chunk in chunks[:5]:
        token_count = token_counter.count(chunk.text)
        print(f"\nChunk {chunk.index}")
        print("Characters:", len(chunk.text))
        print("Tokens:", token_count)
    token_counter = TokenCounter()
    for chunk in chunks:
        chunk.token_count = token_counter.count(chunk.text)
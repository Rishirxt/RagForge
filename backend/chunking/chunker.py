from dataclasses import dataclass, field
from typing import Any


@dataclass
class TextChunk:
    index: int
    text: str
    token_count: int | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


class FixedSizeChunker:
    def __init__(self, chunk_size: int = 500, overlap: int = 50):
        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than 0")

        if overlap < 0 or overlap >= chunk_size:
            raise ValueError("Invalid overlap")

        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk(self, text: str) -> list[TextChunk]:
        text = text.strip()

        if not text:
            return []

        chunks = []
        start = 0
        index = 0

        while start < len(text):
            end = min(start + self.chunk_size, len(text))
            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append(
                    TextChunk(
                        index=index,
                        text=chunk_text,
                        metadata={
                            "chunk_size": self.chunk_size,
                            "overlap": self.overlap,
                            "strategy": "fixed_size",
                        },
                    )
                )
                index += 1

            if end >= len(text):
                break

            start = end - self.overlap

        return chunks

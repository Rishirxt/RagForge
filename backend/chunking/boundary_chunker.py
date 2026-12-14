
from backend.chunking.chunker import TextChunk


class BoundaryAwareChunker:

    def __init__(
        self,
        chunk_size: int = 500,
        overlap: int = 50
    ):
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

            if end < len(text):

                search_area = text[start:end]

                boundaries = [
                    search_area.rfind("\n\n"),
                    search_area.rfind("\n"),
                    search_area.rfind(". "),
                    search_area.rfind("? "),
                    search_area.rfind("! "),
                    search_area.rfind(" ")
                ]

                boundary = max(boundaries)

                if boundary >= self.chunk_size * 0.5:
                    end = start + boundary + 1

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append(
                    TextChunk(
                        index=index,
                        text=chunk_text,
                        metadata={
                            "chunk_size": self.chunk_size,
                            "overlap": self.overlap,
                            "strategy": "boundary_aware"
                        }
                    )
                )
                index += 1

            if end >= len(text):
                break

            next_start = max(start + 1, end - self.overlap)

            while (
                next_start < len(text)
                and not text[next_start - 1].isspace()
                and not text[next_start].isspace()
            ):
                next_start += 1

            start = next_start

        return chunks

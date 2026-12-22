
from typing import Any

from backend.chunking.tokenizer import TokenCounter


class ContextBuilder:
    def __init__(self, token_counter=None):
        self.token_counter = token_counter or TokenCounter()

    def build(
        self,
        retrieved_chunks: list[dict[str, Any]],
        max_tokens: int = 3000,
    ) -> dict[str, Any]:

        if max_tokens <= 0:
            raise ValueError("max_tokens must be greater than zero.")

        context_parts = []
        sources = []
        included_chunks = []

        for chunk in retrieved_chunks:
            text = chunk.get("text", "").strip()

            if not text:
                continue

            source_id = f"S{len(sources) + 1}"
            metadata = chunk.get("metadata") or {}

            source_block = (
                f"[{source_id}]\n"
                f"Chunk: {chunk['chunk_index']}\n"
                f"Content: {text}"
            )

            candidate_context = "\n\n".join(
                context_parts + [source_block]
            )

            candidate_tokens = self.token_counter.count(
                candidate_context
            )

            # Skip chunks that exceed the available budget.
            if candidate_tokens > max_tokens:
                continue

            context_parts.append(source_block)

            source = {
                "source_id": source_id,
                "chunk_id": chunk["chunk_id"],
                "document_id": chunk["document_id"],
                "chunk_index": chunk["chunk_index"],
                "page_number": metadata.get("page_number"),
            }

            sources.append(source)
            included_chunks.append(chunk)

        context_text = "\n\n".join(context_parts)

        return {
            "context_text": context_text,
            "sources": sources,
            "included_chunks": included_chunks,
            "token_count": self.token_counter.count(context_text),
        }

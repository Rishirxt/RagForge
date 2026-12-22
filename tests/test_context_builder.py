
from backend.generation.context_builder import ContextBuilder


class FakeTokenCounter:
    def count(self, text):
        return len(text.split())


def make_chunk(index, text, page_number=1):
    return {
        "chunk_id": f"chunk-{index}",
        "document_id": "document-1",
        "chunk_index": index,
        "text": text,
        "metadata": {"page_number": page_number},
    }


def test_context_builder_preserves_sources():
    builder = ContextBuilder(FakeTokenCounter())

    chunks = [
        make_chunk(0, "Employees must use secure passwords.", 2),
        make_chunk(1, "Passwords must be changed regularly.", 3),
    ]

    result = builder.build(chunks)

    assert len(result["sources"]) == 2
    assert result["sources"][0]["page_number"] == 2
    assert result["sources"][1]["page_number"] == 3
    assert "[S1]" in result["context_text"]
    assert "[S2]" in result["context_text"]


def test_context_builder_respects_token_budget():
    builder = ContextBuilder(FakeTokenCounter())

    chunks = [
        make_chunk(0, "one two three four five"),
        make_chunk(1, "six seven eight nine ten"),
    ]

    result = builder.build(chunks, max_tokens=8)

    assert result["token_count"] <= 8
    assert len(result["included_chunks"]) < len(chunks)


def test_context_builder_skips_empty_chunks():
    builder = ContextBuilder(FakeTokenCounter())

    chunks = [
        make_chunk(0, "   "),
        make_chunk(1, "Valid content here."),
    ]

    result = builder.build(chunks)

    assert len(result["included_chunks"]) == 1
    assert result["sources"][0]["chunk_index"] == 1


def test_context_builder_rejects_invalid_budget():
    builder = ContextBuilder(FakeTokenCounter())

    try:
        builder.build([], max_tokens=0)
        assert False, "Expected ValueError"
    except ValueError:
        pass


from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from backend.generation.pipeline import RAGPipeline


@pytest.fixture
def pipeline():

    retriever = MagicMock()

    retriever.retrieve = AsyncMock(
        return_value=[
            {
                "chunk_id": "chunk-1",
                "document_id": "doc-1",
                "chunk_index": 0,
                "text": "RAG combines retrieval and generation.",
                "metadata": {"page_number": 2},
                "rrf_score": 0.03,
            }
        ]
    )

    llm_provider = MagicMock()

    llm_provider.generate = AsyncMock(
        return_value="RAG combines retrieval and generation. [S1]"
    )

    context_builder = MagicMock()

    context_builder.build.return_value = {
        "context_text": "[S1]\nContent: RAG combines retrieval and generation.",
        "sources": [
            {
                "source_id": "S1",
                "chunk_id": "chunk-1",
                "document_id": "doc-1",
                "chunk_index": 0,
                "page_number": 2,
            }
        ],
        "included_chunks": [{"chunk_id": "chunk-1"}],
        "token_count": 15,
    }

    prompt_manager = MagicMock()

    prompt_manager.build_messages.return_value = [
        {"role": "system", "content": "Answer from context."},
        {"role": "user", "content": "What is RAG?"},
    ]

    rag = RAGPipeline(
        llm_provider=llm_provider,
        retriever=retriever,
        context_builder=context_builder,
        prompt_manager=prompt_manager,
    )

    # Avoid loading the real SentenceTransformer model.
    rag.embedder = SimpleNamespace(
        embed_text=MagicMock(return_value=[0.1] * 384)
    )

    return rag, retriever, context_builder, prompt_manager, llm_provider


@pytest.mark.asyncio
async def test_pipeline_generates_answer(pipeline):

    rag, retriever, context_builder, prompt_manager, llm, = pipeline

    session = MagicMock()

    result = await rag.ask(
        session=session,
        question="What is RAG?",
    )

    assert result["answer"] == (
        "RAG combines retrieval and generation. [S1]"
    )

    assert result["retrieved_count"] == 1
    assert result["included_count"] == 1
    assert result["context_tokens"] == 15

    retriever.retrieve.assert_awaited_once()
    context_builder.build.assert_called_once()
    prompt_manager.build_messages.assert_called_once()
    llm.generate.assert_awaited_once()


@pytest.mark.asyncio
async def test_pipeline_preserves_sources(pipeline):

    rag, *_ = pipeline

    result = await rag.ask(
        session=MagicMock(),
        question="What is RAG?",
    )

    assert result["sources"][0]["source_id"] == "S1"
    assert result["sources"][0]["page_number"] == 2


@pytest.mark.asyncio
async def test_pipeline_rejects_empty_question(pipeline):

    rag, *_ = pipeline

    with pytest.raises(ValueError):
        await rag.ask(
            session=MagicMock(),
            question="   ",
        )


@pytest.mark.asyncio
async def test_pipeline_handles_no_retrieved_chunks(pipeline):

    rag, retriever, context_builder, _, llm = pipeline

    retriever.retrieve.return_value = []

    context_builder.build.return_value = {
        "context_text": "",
        "sources": [],
        "included_chunks": [],
        "token_count": 0,
    }

    result = await rag.ask(
        session=MagicMock(),
        question="What is RAG?",
    )

    assert result["retrieved_count"] == 0
    assert result["included_count"] == 0
    assert result["sources"] == []

    # Gemini should still receive the prompt manager's
    # insufficient-context message.
    llm.generate.assert_awaited_once()

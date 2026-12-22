
import asyncio
from uuid import UUID
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from backend.embeddings.embedder import (
    get_shared_embedding_generator,
)
from backend.retrieval.hybrid_retriever import HybridRetriever
from backend.generation.context_builder import ContextBuilder
from backend.generation.prompt_manager import PromptManager
from backend.generation.providers.base import BaseLLMProvider


class RAGPipeline:

    def __init__(
        self,
        llm_provider: BaseLLMProvider,
        retriever: HybridRetriever | None = None,
        context_builder: ContextBuilder | None = None,
        prompt_manager: PromptManager | None = None,
    ):
        self.llm_provider = llm_provider

        self.retriever = retriever or HybridRetriever()

        self.context_builder = (
            context_builder or ContextBuilder()
        )

        self.prompt_manager = (
            prompt_manager or PromptManager()
        )

        self.embedder = get_shared_embedding_generator()

    async def ask(
        self,
        session: AsyncSession,
        question: str,
        top_k: int = 5,
        max_context_tokens: int = 3000,
        document_id: UUID | None = None,
    ) -> dict[str, Any]:

        if not question or not question.strip():
            raise ValueError("Question cannot be empty.")

        # Step 1: Generate query embedding without blocking
        # the asynchronous event loop.
        query_embedding = await asyncio.to_thread(
            self.embedder.embed_text,
            question.strip(),
        )

        # Step 2: Retrieve relevant chunks.
        retrieved_chunks = await self.retriever.retrieve(
            session=session,
            query=question.strip(),
            top_k=top_k,
            document_id=document_id,
            query_embedding=query_embedding,
        )

        # Step 3: Build context within token budget.
        context = self.context_builder.build(
            retrieved_chunks=retrieved_chunks,
            max_tokens=max_context_tokens,
        )

        # Step 4: Build messages for the LLM.
        messages = self.prompt_manager.build_messages(
            question=question.strip(),
            context=context,
        )

        # Step 5: Generate answer.
        answer = await self.llm_provider.generate(messages)

        # Step 6: Return answer and source information.
        return {
            "question": question.strip(),
            "answer": answer,
            "sources": context["sources"],
            "retrieved_count": len(retrieved_chunks),
            "included_count": len(context["included_chunks"]),
            "context_tokens": context["token_count"],
        }

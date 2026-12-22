
from uuid import UUID

from pydantic import BaseModel, Field


class QueryRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=5000,
    )

    top_k: int = Field(default=5, ge=1, le=20)

    max_context_tokens: int = Field(
        default=3000,
        ge=100,
        le=10000,
    )

    document_id: UUID | None = None


class SourceResponse(BaseModel):

    source_id: str
    chunk_id: str
    document_id: str
    chunk_index: int
    page_number: int | None = None


class QueryResponse(BaseModel):

    question: str
    answer: str
    sources: list[SourceResponse]
    retrieved_count: int
    included_count: int
    context_tokens: int

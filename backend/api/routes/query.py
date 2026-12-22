
from functools import lru_cache
import logging

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.dependencies import get_db
from backend.api.schemas.query import (
    QueryRequest,
    QueryResponse,
)
from backend.generation.pipeline import RAGPipeline
from backend.generation.providers.gemini import GeminiProvider

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api",
    tags=["RAG Query"],
)
logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_rag_pipeline() -> RAGPipeline:

    return RAGPipeline(
        llm_provider=GeminiProvider()
    )


@router.post(
    "/query",
    response_model=QueryResponse,
)
async def query_documents(
    request: QueryRequest,
    session: AsyncSession = Depends(get_db),
):

    try:

        pipeline = get_rag_pipeline()

        result = await pipeline.ask(
            session=session,
            question=request.question,
            top_k=request.top_k,
            max_context_tokens=request.max_context_tokens,
            document_id=request.document_id,
        )

        return result

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except Exception as error:
        logger.exception("RAG query failed")

        raise HTTPException(
            status_code=500,
            detail="An error occurred while processing your query.",
        ) from error

from statistics import mean, stdev
from time import perf_counter

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.dependencies import get_db
from backend.evaluation.dataset import EVALUATION_DATASET
from backend.evaluation.retrieval_evaluator import evaluate_retriever_detailed
from backend.retrieval.bm25_retriever import BM25Retriever
from backend.retrieval.hybrid_retriever import HybridRetriever
from backend.retrieval.retriever import SemanticRetriever

router = APIRouter(prefix="/api", tags=["Evaluation"])


@router.post("/evaluation")
async def run_evaluation(
    top_k: int = Query(default=3, ge=1, le=20),
    repetitions: int = Query(default=1, ge=1, le=5),
    session: AsyncSession = Depends(get_db),
):
    retrievers = {
        "semantic": SemanticRetriever(),
        "bm25": BM25Retriever(),
        "hybrid": HybridRetriever(),
    }
    output: dict[str, dict[str, float | int]] = {}
    started = perf_counter()
    try:
        for name, retriever in retrievers.items():
            durations = []
            runs = []
            for _ in range(repetitions):
                run_started = perf_counter()
                runs.append(await evaluate_retriever_detailed(
                    session=session,
                    retriever=retriever,
                    test_queries=EVALUATION_DATASET,
                    top_k=top_k,
                ))
                durations.append(perf_counter() - run_started)
            last_run = runs[-1]
            output[name] = {
                "precision_at_k": mean(item["precision"] for run in runs for item in run),
                "recall_at_k": mean(item["recall"] for run in runs for item in run),
                "mrr": mean(item["rr"] for run in runs for item in run),
                "hit_rate_at_k": mean(item["hit_rate"] for run in runs for item in run),
                "duration_seconds": sum(durations) / len(durations),
                "duration_std_seconds": stdev(durations) if len(durations) > 1 else 0.0,
                "queries_evaluated": len(last_run),
            }
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=500, detail="Evaluation failed.") from error

    return {
        "top_k": top_k,
        "repetitions": repetitions,
        "dataset_size": len(EVALUATION_DATASET),
        "duration_seconds": perf_counter() - started,
        "results": output,
    }

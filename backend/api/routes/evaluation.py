import asyncio
from statistics import mean, pstdev, stdev
from time import perf_counter

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from backend.api.dependencies import get_db
from backend.evaluation.dataset import DATASET_VERSION, EVALUATION_DATASET
from backend.evaluation.retrieval_evaluator import (
    evaluate_retriever_detailed,
    resolve_ground_truth,
)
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
    started = perf_counter()
    try:
        resolved = await resolve_ground_truth(session, EVALUATION_DATASET)
        query_strings = [item["query"] for item in resolved]
        # One identical embedding set is shared by semantic and hybrid runs.
        embeddings = await asyncio.to_thread(
            retrievers["semantic"].embedder.embed_batch, query_strings
        )
        output = {}
        for name, retriever in retrievers.items():
            durations, runs = [], []
            for _ in range(repetitions):
                run_started = perf_counter()
                runs.append(await evaluate_retriever_detailed(
                    session=session,
                    retriever=retriever,
                    test_queries=resolved,
                    top_k=top_k,
                    query_embeddings=embeddings,
                ))
                durations.append(perf_counter() - run_started)
            last_run = runs[-1]
            all_rows = [item for run in runs for item in run]
            metric_values = {
                "precision_at_k": [item["precision"] for item in all_rows],
                "recall_at_k": [item["recall"] for item in all_rows],
                "mrr": [item["rr"] for item in all_rows],
                "hit_rate_at_k": [item["hit_rate"] for item in all_rows],
            }
            metrics = {}
            for metric, values in metric_values.items():
                metrics[metric] = mean(values) if values else 0.0
                metrics[f"{metric}_std"] = pstdev(values) if len(values) > 1 else 0.0
            latencies = [item["latency_seconds"] for item in all_rows]
            output[name] = {
                **metrics,
                "duration_seconds": mean(durations),
                "duration_std_seconds": stdev(durations) if len(durations) > 1 else 0.0,
                "latency_mean_seconds": mean(latencies) if latencies else 0.0,
                "latency_std_seconds": pstdev(latencies) if len(latencies) > 1 else 0.0,
                "queries_evaluated": len(last_run),
                "per_query": last_run,
                "failed_queries": [item for item in last_run if item["failed"]],
            }
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=500, detail="Evaluation failed.") from error

    return {
        "top_k": top_k,
        "repetitions": repetitions,
        "dataset_version": DATASET_VERSION,
        "dataset_size": len(EVALUATION_DATASET),
        "judgment_count": sum(len(item["relevant_evidence"]) for item in EVALUATION_DATASET),
        "duration_seconds": perf_counter() - started,
        "results": output,
    }

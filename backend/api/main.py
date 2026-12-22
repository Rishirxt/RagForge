
import os

from fastapi import FastAPI

from backend.api.routes.query import router as query_router
from backend.api.routes.documents import router as documents_router
from backend.api.routes.evaluation import router as evaluation_router

from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(
    title="RAGForge",
    description="AI Engineering & RAG Evaluation Platform",
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:3000,http://127.0.0.1:3000",
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(query_router)
app.include_router(documents_router)
app.include_router(evaluation_router)


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "service": "ragforge",
    }

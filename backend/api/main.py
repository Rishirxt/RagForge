from fastapi import FastAPI

app = FastAPI(
    title="RAGForge",
    description="AI Engineering & RAG Evaluation Platform",
    version="0.1.0"
)


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ragforge"
    }
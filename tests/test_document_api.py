from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from backend.api.dependencies import get_db
from backend.api.main import app
from backend.api.routes import evaluation as evaluation_routes


def test_document_upload_rejects_unsupported_file_type():
    session = AsyncMock()

    async def override_db():
        yield session

    app.dependency_overrides[get_db] = override_db
    try:
        response = TestClient(app).post(
            "/api/documents",
            files={"file": ("notes.docx", b"not supported")},
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 415
    assert "PDF, TXT, or Markdown" in response.json()["detail"]


def test_delete_missing_document_returns_not_found():
    session = AsyncMock()
    session.get.return_value = None

    async def override_db():
        yield session

    app.dependency_overrides[get_db] = override_db
    try:
        response = TestClient(app).delete(
            "/api/documents/00000000-0000-0000-0000-000000000001"
        )
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 404
    assert response.json()["detail"] == "Document not found."


def test_evaluation_reports_missing_benchmark_data():
    session = AsyncMock()

    async def override_db():
        yield session

    app.dependency_overrides[get_db] = override_db
    try:
        with (
            patch.object(evaluation_routes, "SemanticRetriever", return_value=object()),
            patch.object(evaluation_routes, "BM25Retriever", return_value=object()),
            patch.object(evaluation_routes, "HybridRetriever", return_value=object()),
            patch.object(
                evaluation_routes,
                "evaluate_retriever_detailed",
                new=AsyncMock(side_effect=ValueError("Benchmark chunks are missing.")),
            ),
        ):
            response = TestClient(app).post("/api/evaluation")
    finally:
        app.dependency_overrides.pop(get_db, None)

    assert response.status_code == 422
    assert response.json()["detail"] == "Benchmark chunks are missing."

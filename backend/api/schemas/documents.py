from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class DocumentResponse(BaseModel):
    id: UUID
    title: str
    source: str
    file_type: str
    created_at: datetime
    chunk_count: int
    size_bytes: int


class DashboardResponse(BaseModel):
    total_documents: int
    total_chunks: int
    recent_documents: list[DocumentResponse]

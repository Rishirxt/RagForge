from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from backend.ingestion.pdf_loader import PDFLoader
from backend.ingestion.txt_loader import TXTLoader
from backend.ingestion.markdown_loader import MarkdownLoader
from backend.ingestion.repository import DocumentRepository


class IngestionService:

    def __init__(self):
        self.pdf_loader = PDFLoader()
        self.txt_loader = TXTLoader()
        self.markdown_loader = MarkdownLoader()

    async def ingest(
        self,
        file_path: str,
        session: AsyncSession
    ):
        extension = Path(file_path).suffix.lower()

        if extension == ".pdf":
            document = self.pdf_loader.load(file_path)

        elif extension == ".txt":
            document = self.txt_loader.load(file_path)

        elif extension == ".md":
            document = self.markdown_loader.load(file_path)

        else:
            raise ValueError(
                f"Unsupported file type: {extension}"
            )

        saved_document = await DocumentRepository.save(
            session,
            document
        )

        return saved_document
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.core.models import Document
from backend.ingestion.document import NormalizedDocument


class DocumentRepository:

    @staticmethod
    async def get_by_checksum(
        session: AsyncSession,
        checksum: str
    ) -> Document | None:

        result = await session.execute(
            select(Document).where(
                Document.checksum == checksum
            )
        )

        return result.scalar_one_or_none()

    @staticmethod
    async def save(
        session: AsyncSession,
        document: NormalizedDocument
    ) -> Document:

        existing_document = await DocumentRepository.get_by_checksum(
            session,
            document.checksum
        )

        if existing_document:
            return existing_document

        db_document = Document(
            title=document.title,
            source=document.source,
            file_type=document.file_type,
            checksum=document.checksum,
            metadata_=document.metadata
        )

        session.add(db_document)

        await session.commit()
        await session.refresh(db_document)

        return db_document
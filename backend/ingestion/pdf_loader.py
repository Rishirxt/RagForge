from pathlib import Path
import hashlib

from pypdf import PdfReader

from backend.ingestion.document import NormalizedDocument


class PDFLoader:

    def load(self, file_path: str) -> NormalizedDocument:

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        if path.suffix.lower() != ".pdf":
            raise ValueError(
                "PDFLoader can only load PDF files"
            )

        reader = PdfReader(str(path))

        pages = []
        page_records = []

        for page_number, page in enumerate(reader.pages, start=1):
            text = page.extract_text()

            if text:
                text = text.strip()
                if text:
                    pages.append(text)
                    page_records.append({"page_number": page_number, "text": text})

        full_text = "\n\n".join(pages)

        checksum = self._calculate_checksum(path)

        return NormalizedDocument(
            title=path.stem,
            source=str(path),
            file_type="pdf",
            text=full_text,
            checksum=checksum,
            metadata={
                "page_count": len(reader.pages)
            },
            pages=page_records,
        )

    @staticmethod
    def _calculate_checksum(path: Path) -> str:

        sha256 = hashlib.sha256()

        with open(path, "rb") as file:
            while chunk := file.read(8192):
                sha256.update(chunk)

        return sha256.hexdigest()

from pathlib import Path
import hashlib

from backend.ingestion.document import NormalizedDocument


class MarkdownLoader:

    def load(self, file_path: str) -> NormalizedDocument:

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        if path.suffix.lower() != ".md":
            raise ValueError("MarkdownLoader can only load Markdown files")

        text = path.read_text(encoding="utf-8")

        checksum = self._calculate_checksum(path)

        return NormalizedDocument(
            title=path.stem,
            source=str(path),
            file_type="markdown",
            text=text,
            checksum=checksum,
            metadata={}
        )

    @staticmethod
    def _calculate_checksum(path: Path) -> str:

        sha256 = hashlib.sha256()

        with open(path, "rb") as file:
            while chunk := file.read(8192):
                sha256.update(chunk)

        return sha256.hexdigest()
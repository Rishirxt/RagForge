from dataclasses import dataclass, field
from typing import Any


@dataclass
class NormalizedDocument:
    title: str
    source: str
    file_type: str
    text: str
    checksum: str
    metadata: dict[str, Any] = field(default_factory=dict)
    # One-based source page numbers paired with extracted page text.
    pages: list[dict[str, Any]] = field(default_factory=list)

from __future__ import annotations

from pathlib import Path

from pypdf import PdfReader

from local_study_copilot.domain.models import LoadedDocument


class LocalDocumentReader:
    _supported_suffixes = {".md", ".markdown", ".txt", ".pdf"}

    def supported(self, path: Path) -> bool:
        return path.suffix.lower() in self._supported_suffixes

    def read(self, path: Path) -> LoadedDocument:
        if not self.supported(path):
            raise ValueError(f"Unsupported file type: {path.suffix}")

        text = self._read_pdf(path) if path.suffix.lower() == ".pdf" else self._read_text(path)
        return LoadedDocument(source=str(path), text=text)

    def _read_text(self, path: Path) -> str:
        return path.read_text(encoding="utf-8", errors="replace")

    def _read_pdf(self, path: Path) -> str:
        reader = PdfReader(str(path))
        page_texts = [page.extract_text() or "" for page in reader.pages]
        return "\n\n".join(page_texts)

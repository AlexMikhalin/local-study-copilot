from __future__ import annotations

import re
import uuid

from local_study_copilot.domain.models import DocumentChunk, LoadedDocument


class TextChunker:
    def __init__(self, chunk_size: int, overlap: int) -> None:
        if chunk_size <= 0:
            raise ValueError("chunk_size must be greater than zero.")
        if overlap < 0:
            raise ValueError("overlap cannot be negative.")
        if overlap >= chunk_size:
            raise ValueError("overlap must be smaller than chunk_size.")

        self._chunk_size = chunk_size
        self._overlap = overlap

    def chunk(self, document: LoadedDocument) -> list[DocumentChunk]:
        normalized_text = _normalize_text(document.text)
        if not normalized_text:
            return []

        chunks = []
        start = 0
        chunk_index = 0

        while start < len(normalized_text):
            end = min(start + self._chunk_size, len(normalized_text))
            end = self._move_to_word_boundary(normalized_text, start, end)
            chunk_text = normalized_text[start:end].strip()

            if chunk_text:
                chunks.append(
                    DocumentChunk(
                        id=_chunk_id(document.source, chunk_index, chunk_text),
                        source=document.source,
                        index=chunk_index,
                        text=chunk_text,
                    )
                )
                chunk_index += 1

            if end >= len(normalized_text):
                break

            start = max(0, end - self._overlap)

        return chunks

    def _move_to_word_boundary(self, text: str, start: int, end: int) -> int:
        if end == len(text):
            return end

        boundary = max(text.rfind("\n", start, end), text.rfind(". ", start, end), text.rfind(" ", start, end))
        if boundary <= start:
            return end

        return boundary + 1


def _normalize_text(text: str) -> str:
    compacted = re.sub(r"[ \t]+", " ", text)
    compacted = re.sub(r"\n{3,}", "\n\n", compacted)
    return compacted.strip()


def _chunk_id(source: str, index: int, text: str) -> str:
    value = f"{source}:{index}:{text}"
    return str(uuid.uuid5(uuid.NAMESPACE_URL, value))

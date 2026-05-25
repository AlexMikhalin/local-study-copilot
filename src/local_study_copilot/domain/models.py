from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LoadedDocument:
    source: str
    text: str


@dataclass(frozen=True)
class DocumentChunk:
    id: str
    source: str
    index: int
    text: str


@dataclass(frozen=True)
class RetrievedChunk:
    source: str
    index: int
    text: str
    score: float


@dataclass(frozen=True)
class IngestResult:
    files_indexed: int
    chunks_indexed: int


@dataclass(frozen=True)
class ChatAnswer:
    answer: str
    sources: tuple[str, ...]

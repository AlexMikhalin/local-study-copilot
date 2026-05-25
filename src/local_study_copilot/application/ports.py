from __future__ import annotations

from pathlib import Path
from typing import Protocol

from local_study_copilot.domain.models import DocumentChunk, LoadedDocument, RetrievedChunk


class DocumentReader(Protocol):
    def read(self, path: Path) -> LoadedDocument:
        """Read one supported document from disk."""

    def supported(self, path: Path) -> bool:
        """Return whether this reader can read the path."""


class EmbeddingGenerator(Protocol):
    async def embed_text(self, text: str) -> list[float]:
        """Create one embedding vector."""

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        """Create embedding vectors for multiple texts."""


class VectorStore(Protocol):
    async def upsert_chunks(self, chunks: list[DocumentChunk], embeddings: list[list[float]]) -> None:
        """Store chunks and their vectors."""

    async def search(self, query_embedding: list[float], limit: int) -> list[RetrievedChunk]:
        """Find chunks that are semantically similar to the query vector."""


class ChatModel(Protocol):
    async def answer(self, question: str, context: list[RetrievedChunk]) -> str:
        """Answer a question using retrieved context."""

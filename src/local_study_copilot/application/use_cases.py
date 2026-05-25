from __future__ import annotations

from pathlib import Path

from local_study_copilot.application.chunking import TextChunker
from local_study_copilot.application.ports import ChatModel, DocumentReader, EmbeddingGenerator, VectorStore
from local_study_copilot.domain.models import ChatAnswer, DocumentChunk, IngestResult


class IngestDocumentsUseCase:
    def __init__(
        self,
        document_reader: DocumentReader,
        chunker: TextChunker,
        embeddings: EmbeddingGenerator,
        vector_store: VectorStore,
    ) -> None:
        self._document_reader = document_reader
        self._chunker = chunker
        self._embeddings = embeddings
        self._vector_store = vector_store

    async def execute(self, path: Path) -> IngestResult:
        document_paths = self._supported_files(path)
        all_chunks: list[DocumentChunk] = []

        for document_path in document_paths:
            document = self._document_reader.read(document_path)
            all_chunks.extend(self._chunker.chunk(document))

        if not all_chunks:
            return IngestResult(files_indexed=len(document_paths), chunks_indexed=0)

        vectors = await self._embeddings.embed_texts([chunk.text for chunk in all_chunks])
        await self._vector_store.upsert_chunks(all_chunks, vectors)

        return IngestResult(files_indexed=len(document_paths), chunks_indexed=len(all_chunks))

    def _supported_files(self, path: Path) -> list[Path]:
        resolved_path = path.expanduser().resolve()
        if not resolved_path.exists():
            raise FileNotFoundError(f"Path does not exist: {resolved_path}")

        if resolved_path.is_file():
            if not self._document_reader.supported(resolved_path):
                raise ValueError(f"Unsupported file type: {resolved_path.suffix}")
            return [resolved_path]

        files = [
            file_path
            for file_path in resolved_path.rglob("*")
            if file_path.is_file() and self._document_reader.supported(file_path)
        ]
        return sorted(files)


class AskQuestionUseCase:
    def __init__(
        self,
        embeddings: EmbeddingGenerator,
        vector_store: VectorStore,
        chat_model: ChatModel,
        top_k: int,
    ) -> None:
        self._embeddings = embeddings
        self._vector_store = vector_store
        self._chat_model = chat_model
        self._top_k = top_k

    async def execute(self, question: str) -> ChatAnswer:
        normalized_question = question.strip()
        if not normalized_question:
            raise ValueError("Question cannot be empty.")

        query_embedding = await self._embeddings.embed_text(normalized_question)
        context = await self._vector_store.search(query_embedding, self._top_k)
        answer = await self._chat_model.answer(normalized_question, context)
        sources = tuple(dict.fromkeys(chunk.source for chunk in context))

        return ChatAnswer(answer=answer, sources=sources)

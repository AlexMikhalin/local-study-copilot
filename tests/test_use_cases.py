from pathlib import Path

import pytest

from local_study_copilot.application.chunking import TextChunker
from local_study_copilot.application.use_cases import AskQuestionUseCase, IngestDocumentsUseCase
from local_study_copilot.domain.models import LoadedDocument, RetrievedChunk


class FakeReader:
    def supported(self, path: Path) -> bool:
        return path.suffix == ".md"

    def read(self, path: Path) -> LoadedDocument:
        return LoadedDocument(source=str(path), text="Semantic Kernel works with local models.")


class FakeEmbeddings:
    async def embed_text(self, text: str) -> list[float]:
        return [1.0, 0.0]

    async def embed_texts(self, texts: list[str]) -> list[list[float]]:
        return [[1.0, 0.0] for _ in texts]


class FakeVectorStore:
    def __init__(self) -> None:
        self.upserted_count = 0

    async def upsert_chunks(self, chunks, embeddings) -> None:
        self.upserted_count = len(chunks)

    async def search(self, query_embedding, limit) -> list[RetrievedChunk]:
        return [
            RetrievedChunk(
                source="notes.md",
                index=0,
                text="Semantic Kernel works with local models.",
                score=0.98,
            )
        ]


class FakeChatModel:
    async def answer(self, question: str, context: list[RetrievedChunk]) -> str:
        return "It uses Semantic Kernel with local models."


@pytest.mark.asyncio
async def test_ingest_documents_indexes_supported_file(tmp_path: Path) -> None:
    file_path = tmp_path / "notes.md"
    file_path.write_text("content", encoding="utf-8")
    vector_store = FakeVectorStore()
    use_case = IngestDocumentsUseCase(
        document_reader=FakeReader(),
        chunker=TextChunker(chunk_size=200, overlap=20),
        embeddings=FakeEmbeddings(),
        vector_store=vector_store,
    )

    result = await use_case.execute(file_path)

    assert result.files_indexed == 1
    assert result.chunks_indexed == 1
    assert vector_store.upserted_count == 1


@pytest.mark.asyncio
async def test_ask_question_returns_answer_with_sources() -> None:
    use_case = AskQuestionUseCase(
        embeddings=FakeEmbeddings(),
        vector_store=FakeVectorStore(),
        chat_model=FakeChatModel(),
        top_k=3,
    )

    answer = await use_case.execute("How does it work?")

    assert answer.answer == "It uses Semantic Kernel with local models."
    assert answer.sources == ("notes.md",)

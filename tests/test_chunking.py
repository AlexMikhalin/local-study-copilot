from local_study_copilot.application.chunking import TextChunker
from local_study_copilot.domain.models import LoadedDocument


def test_chunker_splits_large_documents() -> None:
    document = LoadedDocument(source="notes.md", text="Alpha beta gamma. " * 100)
    chunker = TextChunker(chunk_size=120, overlap=20)

    chunks = chunker.chunk(document)

    assert len(chunks) > 1
    assert chunks[0].source == "notes.md"
    assert chunks[0].index == 0
    assert all(len(chunk.text) <= 120 for chunk in chunks)


def test_chunker_ignores_empty_text() -> None:
    document = LoadedDocument(source="empty.md", text=" \n\n ")
    chunker = TextChunker(chunk_size=120, overlap=20)

    chunks = chunker.chunk(document)

    assert chunks == []

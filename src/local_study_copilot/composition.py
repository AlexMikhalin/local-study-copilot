from __future__ import annotations

from dataclasses import dataclass

from local_study_copilot.application.chunking import TextChunker
from local_study_copilot.application.use_cases import AskQuestionUseCase, IngestDocumentsUseCase
from local_study_copilot.config import AppSettings
from local_study_copilot.infrastructure.document_reader import LocalDocumentReader
from local_study_copilot.infrastructure.ollama_embeddings import OllamaEmbeddingGenerator
from local_study_copilot.infrastructure.qdrant_store import QdrantVectorStore
from local_study_copilot.infrastructure.semantic_kernel_chat import SemanticKernelOllamaChatModel


@dataclass(frozen=True)
class ApplicationContainer:
    settings: AppSettings
    ingest_documents: IngestDocumentsUseCase
    ask_question: AskQuestionUseCase


def build_container(settings: AppSettings) -> ApplicationContainer:
    document_reader = LocalDocumentReader()
    chunker = TextChunker(chunk_size=settings.chunk_size, overlap=settings.chunk_overlap)
    embeddings = OllamaEmbeddingGenerator(host=settings.ollama_host, model=settings.embedding_model)
    vector_store = QdrantVectorStore(url=settings.qdrant_url, collection_name=settings.qdrant_collection)
    chat_model = SemanticKernelOllamaChatModel(host=settings.ollama_host, model=settings.chat_model)

    ingest_documents = IngestDocumentsUseCase(
        document_reader=document_reader,
        chunker=chunker,
        embeddings=embeddings,
        vector_store=vector_store,
    )
    ask_question = AskQuestionUseCase(
        embeddings=embeddings,
        vector_store=vector_store,
        chat_model=chat_model,
        top_k=settings.top_k,
    )

    return ApplicationContainer(
        settings=settings,
        ingest_documents=ingest_documents,
        ask_question=ask_question,
    )

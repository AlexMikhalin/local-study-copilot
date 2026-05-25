from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class AppSettings:
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "local_study_copilot"
    ollama_host: str = "http://localhost:11434"
    chat_model: str = "llama3.2:3b"
    embedding_model: str = "nomic-embed-text"
    chunk_size: int = 1200
    chunk_overlap: int = 200
    top_k: int = 5

    @classmethod
    def from_env(cls) -> AppSettings:
        return cls(
            api_host=os.getenv("LOCAL_STUDY_API_HOST", cls.api_host),
            api_port=_read_int("LOCAL_STUDY_API_PORT", cls.api_port),
            qdrant_url=os.getenv("LOCAL_STUDY_QDRANT_URL", cls.qdrant_url),
            qdrant_collection=os.getenv("LOCAL_STUDY_COLLECTION", cls.qdrant_collection),
            ollama_host=os.getenv("LOCAL_STUDY_OLLAMA_HOST", cls.ollama_host),
            chat_model=os.getenv("LOCAL_STUDY_CHAT_MODEL", cls.chat_model),
            embedding_model=os.getenv("LOCAL_STUDY_EMBEDDING_MODEL", cls.embedding_model),
            chunk_size=_read_int("LOCAL_STUDY_CHUNK_SIZE", cls.chunk_size),
            chunk_overlap=_read_int("LOCAL_STUDY_CHUNK_OVERLAP", cls.chunk_overlap),
            top_k=_read_int("LOCAL_STUDY_TOP_K", cls.top_k),
        )


def _read_int(name: str, default: int) -> int:
    raw_value = os.getenv(name)
    if raw_value is None:
        return default

    try:
        return int(raw_value)
    except ValueError as error:
        raise ValueError(f"{name} must be an integer.") from error

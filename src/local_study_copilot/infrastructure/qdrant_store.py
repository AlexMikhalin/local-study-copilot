from __future__ import annotations

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, PointStruct, VectorParams

from local_study_copilot.domain.models import DocumentChunk, RetrievedChunk


class QdrantVectorStore:
    def __init__(self, url: str, collection_name: str) -> None:
        self._client = QdrantClient(url=url)
        self._collection_name = collection_name

    async def upsert_chunks(self, chunks: list[DocumentChunk], embeddings: list[list[float]]) -> None:
        if len(chunks) != len(embeddings):
            raise ValueError("chunks and embeddings must have the same length.")
        if not chunks:
            return

        vector_size = len(embeddings[0])
        self._ensure_collection(vector_size)

        points = [
            PointStruct(
                id=chunk.id,
                vector=embedding,
                payload={
                    "source": chunk.source,
                    "index": chunk.index,
                    "text": chunk.text,
                },
            )
            for chunk, embedding in zip(chunks, embeddings)
        ]
        self._client.upsert(collection_name=self._collection_name, points=points)

    async def search(self, query_embedding: list[float], limit: int) -> list[RetrievedChunk]:
        self._ensure_collection(len(query_embedding))
        results = self._search_points(query_embedding, limit)

        chunks = []
        for result in results:
            payload = result.payload or {}
            chunks.append(
                RetrievedChunk(
                    source=str(payload.get("source", "unknown")),
                    index=int(payload.get("index", 0)),
                    text=str(payload.get("text", "")),
                    score=float(result.score),
                )
            )
        return chunks

    def _ensure_collection(self, vector_size: int) -> None:
        if self._client.collection_exists(self._collection_name):
            return

        self._client.create_collection(
            collection_name=self._collection_name,
            vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
        )

    def _search_points(self, query_embedding: list[float], limit: int):
        if hasattr(self._client, "query_points"):
            response = self._client.query_points(
                collection_name=self._collection_name,
                query=query_embedding,
                limit=limit,
                with_payload=True,
            )
            return response.points

        return self._client.search(
            collection_name=self._collection_name,
            query_vector=query_embedding,
            limit=limit,
            with_payload=True,
        )

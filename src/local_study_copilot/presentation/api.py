from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from local_study_copilot.application.use_cases import AskQuestionUseCase, IngestDocumentsUseCase


class DocumentPathRequest(BaseModel):
    path: str = Field(min_length=1)


class ChatRequest(BaseModel):
    question: str = Field(min_length=1)


class IngestResponse(BaseModel):
    files_indexed: int
    chunks_indexed: int


class ChatResponse(BaseModel):
    answer: str
    sources: list[str]


def create_app(ingest_documents: IngestDocumentsUseCase, ask_question: AskQuestionUseCase) -> FastAPI:
    app = FastAPI(title="Local Study Copilot", version="0.1.0")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/documents/path", response_model=IngestResponse)
    async def ingest_path(request: DocumentPathRequest) -> IngestResponse:
        try:
            result = await ingest_documents.execute(Path(request.path))
        except (FileNotFoundError, ValueError) as error:
            raise HTTPException(status_code=400, detail=str(error)) from error

        return IngestResponse(files_indexed=result.files_indexed, chunks_indexed=result.chunks_indexed)

    @app.post("/documents/upload", response_model=IngestResponse)
    async def upload_document(file: UploadFile = File(...)) -> IngestResponse:
        upload_dir = Path(".local-study-copilot/uploads").resolve()
        upload_dir.mkdir(parents=True, exist_ok=True)
        target_path = upload_dir / Path(file.filename or "uploaded-document").name
        target_path.write_bytes(await file.read())

        try:
            result = await ingest_documents.execute(target_path)
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error

        return IngestResponse(files_indexed=result.files_indexed, chunks_indexed=result.chunks_indexed)

    @app.post("/chat", response_model=ChatResponse)
    async def chat(request: ChatRequest) -> ChatResponse:
        try:
            answer = await ask_question.execute(request.question)
        except ValueError as error:
            raise HTTPException(status_code=400, detail=str(error)) from error

        return ChatResponse(answer=answer.answer, sources=list(answer.sources))

    return app

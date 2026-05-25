from __future__ import annotations

import asyncio
from pathlib import Path

from local_study_copilot.application.use_cases import AskQuestionUseCase, IngestDocumentsUseCase


class ConsoleChat:
    def __init__(self, ingest_documents: IngestDocumentsUseCase, ask_question: AskQuestionUseCase) -> None:
        self._ingest_documents = ingest_documents
        self._ask_question = ask_question

    async def run(self) -> None:
        print("Local Study Copilot")
        print("Commands: /add <path>, /exit")

        while True:
            user_input = await asyncio.to_thread(input, "\nYou> ")
            message = user_input.strip()

            if not message:
                continue
            if message.lower() in {"/exit", "exit", "quit"}:
                print("Goodbye.")
                return
            if message.startswith("/add "):
                await self._handle_add(message.removeprefix("/add ").strip())
                continue

            await self._handle_question(message)

    async def _handle_add(self, raw_path: str) -> None:
        if not raw_path:
            print("Provide a file or folder path.")
            return

        try:
            result = await self._ingest_documents.execute(Path(raw_path))
        except Exception as error:
            print(f"Could not index documents: {error}")
            return

        print(f"Indexed {result.files_indexed} file(s), {result.chunks_indexed} chunk(s).")

    async def _handle_question(self, question: str) -> None:
        try:
            answer = await self._ask_question.execute(question)
        except Exception as error:
            print(f"Could not answer: {error}")
            return

        print(f"\nAssistant> {answer.answer}")
        if answer.sources:
            print("\nSources:")
            for source in answer.sources:
                print(f"- {source}")

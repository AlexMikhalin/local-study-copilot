from __future__ import annotations

import asyncio
from pathlib import Path

from local_study_copilot.composition import build_container
from local_study_copilot.config import AppSettings


async def main() -> None:
    settings = AppSettings(qdrant_collection="local_study_copilot_smoke")
    container = build_container(settings)

    ingest_result = await container.ingest_documents.execute(Path("examples/study-notes.md"))
    print(f"Indexed {ingest_result.files_indexed} file(s), {ingest_result.chunks_indexed} chunk(s).")

    answer = await container.ask_question.execute("How does Local Study Copilot answer a user question?")
    print(answer.answer)
    print("Sources:")
    for source in answer.sources:
        print(f"- {source}")


if __name__ == "__main__":
    asyncio.run(main())

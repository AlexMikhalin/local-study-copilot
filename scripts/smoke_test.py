from __future__ import annotations

import asyncio
import hashlib
from pathlib import Path

from local_study_copilot.composition import build_container
from local_study_copilot.config import AppSettings


async def main() -> None:
    settings = AppSettings(qdrant_collection=_smoke_collection_name(Path.cwd()))
    container = build_container(settings)

    ingest_result = await container.ingest_documents.execute(Path("examples/study-notes.md"))
    print(f"Indexed {ingest_result.files_indexed} file(s), {ingest_result.chunks_indexed} chunk(s).")

    answer = await container.ask_question.execute("How does Local Study Copilot answer a user question?")
    print(answer.answer)
    print("Sources:")
    for source in answer.sources:
        print(f"- {source}")


def _smoke_collection_name(project_path: Path) -> str:
    path_hash = hashlib.sha1(str(project_path.resolve()).encode("utf-8")).hexdigest()[:10]
    return f"local_study_copilot_smoke_{path_hash}"


if __name__ == "__main__":
    asyncio.run(main())

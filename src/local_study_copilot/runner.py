from __future__ import annotations

import argparse
import asyncio
import threading

import uvicorn

from local_study_copilot.composition import build_container
from local_study_copilot.config import AppSettings
from local_study_copilot.presentation.api import create_app
from local_study_copilot.presentation.console_chat import ConsoleChat


def main() -> None:
    args = _parse_args()
    settings = AppSettings.from_env()
    container = build_container(settings)
    app = create_app(container.ingest_documents, container.ask_question)

    if args.chat_only:
        asyncio.run(ConsoleChat(container.ingest_documents, container.ask_question).run())
        return

    if args.api_only:
        uvicorn.run(app, host=settings.api_host, port=settings.api_port)
        return

    server = _BackgroundApiServer(app, settings.api_host, settings.api_port)
    server.start()
    print(f"API: http://{settings.api_host}:{settings.api_port}")

    try:
        asyncio.run(ConsoleChat(container.ingest_documents, container.ask_question).run())
    finally:
        server.stop()


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run Local Study Copilot.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--api-only", action="store_true", help="Run only the FastAPI backend.")
    mode.add_argument("--chat-only", action="store_true", help="Run only the console chat.")
    return parser.parse_args()


class _BackgroundApiServer:
    def __init__(self, app, host: str, port: int) -> None:
        config = uvicorn.Config(app, host=host, port=port, log_level="warning")
        self._server = uvicorn.Server(config)
        self._thread = threading.Thread(target=self._run, daemon=True)

    def start(self) -> None:
        self._thread.start()

    def stop(self) -> None:
        self._server.should_exit = True
        self._thread.join(timeout=5)

    def _run(self) -> None:
        asyncio.run(self._server.serve())

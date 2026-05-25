from __future__ import annotations

from local_study_copilot.domain.models import RetrievedChunk


class SemanticKernelOllamaChatModel:
    def __init__(self, host: str, model: str) -> None:
        self._host = host
        self._model = model
        self._agent = self._create_agent()

    async def answer(self, question: str, context: list[RetrievedChunk]) -> str:
        if not context:
            return "I do not have indexed context yet. Add a document with /add and ask again."

        prompt = _build_prompt(question, context)
        response = await self._agent.get_response(messages=prompt)
        content = getattr(response, "content", None)
        return str(content or response).strip()

    def _create_agent(self):
        try:
            from semantic_kernel.agents import ChatCompletionAgent
            from semantic_kernel.connectors.ai.ollama import OllamaChatCompletion
        except ImportError as error:
            raise RuntimeError(
                "Semantic Kernel with Ollama support is not installed. "
                'Install dependencies with: python -m pip install -e ".[dev]"'
            ) from error

        service = OllamaChatCompletion(
            ai_model_id=self._model,
            host=self._host,
            service_id="local-ollama",
        )
        return ChatCompletionAgent(
            service=service,
            name="LocalStudyCopilot",
            instructions=(
                "You are a local study assistant. Answer using only the provided context. "
                "If the answer is not present in the context, say that you do not know from the indexed documents."
            ),
        )


def _build_prompt(question: str, context: list[RetrievedChunk]) -> str:
    context_lines = []
    for position, chunk in enumerate(context, start=1):
        context_lines.append(
            f"[{position}] Source: {chunk.source} | Chunk: {chunk.index} | Score: {chunk.score:.4f}\n{chunk.text}"
        )

    joined_context = "\n\n".join(context_lines)
    return (
        "Use the following indexed document context to answer the question.\n\n"
        f"Context:\n{joined_context}\n\n"
        f"Question: {question}\n\n"
        "Answer with a concise explanation and mention source numbers when useful."
    )

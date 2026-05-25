# Semantic Search Notes

Semantic search finds documents by meaning instead of only matching exact keywords.

Local Study Copilot uses three main steps:

1. Split source documents into readable chunks.
2. Create embeddings for each chunk with Ollama.
3. Store vectors and source metadata in Qdrant.

When a user asks a question, the app embeds the question, retrieves the closest chunks from Qdrant, and sends those chunks to the chat model as grounded context.

The project is local-first, so documents stay on the user's machine.

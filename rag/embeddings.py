"""Text embeddings for the local knowledge base.

Uses ChromaDB's built-in ONNX build of all-MiniLM-L6-v2: the same model the
existing vectors in data/chroma_db were made with, without pulling in PyTorch
and sentence-transformers (which made the backend too large for small hosts).
The model (~80 MB) downloads on first use and is cached.
"""
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

MODEL_NAME = "all-MiniLM-L6-v2"

_embedder = None


def _get_embedder():
    global _embedder
    if _embedder is None:
        _embedder = DefaultEmbeddingFunction()
    return _embedder


def get_embedding(text: str):
    return [float(x) for x in _get_embedder()([text])[0]]

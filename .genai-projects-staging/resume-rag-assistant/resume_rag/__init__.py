"""Core package for the local resume RAG assistant."""

from .retrieval import LocalRetriever, chunk_text

__all__ = ["LocalRetriever", "chunk_text"]

"""Dependency-free chunking and TF-IDF retrieval."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass


TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9+#.]+")


def tokenize(text: str) -> list[str]:
    return [token.lower() for token in TOKEN_PATTERN.findall(text)]


def chunk_text(text: str, size: int = 120, overlap: int = 25) -> list[str]:
    """Split text into word chunks while retaining a small overlap."""
    if size <= 0 or overlap < 0 or overlap >= size:
        raise ValueError("size must be positive and overlap smaller than size")

    words = text.split()
    if not words:
        return []

    step = size - overlap
    return [" ".join(words[start : start + size]) for start in range(0, len(words), step)]


@dataclass(frozen=True)
class SearchResult:
    text: str
    score: float


class LocalRetriever:
    """Small in-memory retriever suitable for a single résumé."""

    def __init__(self, chunks: list[str]):
        self.chunks = [chunk.strip() for chunk in chunks if chunk.strip()]
        self._counts = [Counter(tokenize(chunk)) for chunk in self.chunks]
        self._idf = self._build_idf()

    def _build_idf(self) -> dict[str, float]:
        document_count = len(self._counts)
        terms = {term for counts in self._counts for term in counts}
        return {
            term: math.log((document_count + 1) / (1 + sum(term in counts for counts in self._counts))) + 1
            for term in terms
        }

    def search(self, question: str, limit: int = 4) -> list[SearchResult]:
        query = Counter(tokenize(question))
        scored: list[SearchResult] = []

        for chunk, counts in zip(self.chunks, self._counts, strict=True):
            shared = query.keys() & counts.keys()
            score = sum(query[term] * counts[term] * self._idf.get(term, 1.0) ** 2 for term in shared)
            if score:
                scored.append(SearchResult(text=chunk, score=score))

        return sorted(scored, key=lambda item: item.score, reverse=True)[:limit]

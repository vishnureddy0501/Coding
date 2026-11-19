"""Deterministic checks for LLM answers."""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class Score:
    passed: bool
    missing_keywords: list[str]
    found_forbidden: list[str]
    within_length: bool

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def evaluate_answer(
    answer: str,
    required_keywords: list[str] | None = None,
    forbidden_phrases: list[str] | None = None,
    max_words: int | None = None,
) -> Score:
    normalized = answer.lower()
    required_keywords = required_keywords or []
    forbidden_phrases = forbidden_phrases or []
    missing = [keyword for keyword in required_keywords if keyword.lower() not in normalized]
    forbidden = [phrase for phrase in forbidden_phrases if phrase.lower() in normalized]
    within_length = max_words is None or len(answer.split()) <= max_words
    return Score(
        passed=not missing and not forbidden and within_length,
        missing_keywords=missing,
        found_forbidden=forbidden,
        within_length=within_length,
    )

"""Tenant-safe retrieval for Customer Success records."""

from __future__ import annotations

import re
from dataclasses import dataclass


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-zA-Z0-9]+", text.lower()))


@dataclass(frozen=True)
class Record:
    record_id: str
    tenant_id: str
    module_name: str
    title: str
    description: str
    status: str

    @classmethod
    def from_dict(cls, value: dict[str, str]) -> "Record":
        return cls(**value)


def retrieve(
    records: list[Record], tenant_id: str, question: str, module_name: str | None = None, limit: int = 5
) -> list[Record]:
    """Return relevant records after applying tenant and optional module filters."""
    query_terms = words(question)
    scored: list[tuple[int, Record]] = []

    for record in records:
        if record.tenant_id != tenant_id:
            continue
        if module_name and record.module_name != module_name:
            continue
        searchable = words(f"{record.title} {record.description} {record.status}")
        score = len(query_terms & searchable)
        if score:
            scored.append((score, record))

    scored.sort(key=lambda item: (item[0], item[1].title), reverse=True)
    return [record for _, record in scored[:limit]]


def build_prompt(question: str, records: list[Record]) -> str:
    sources = "\n".join(
        f"[{record.record_id}] {record.module_name} | {record.title} | {record.status} | {record.description}"
        for record in records
    )
    return (
        "You are a Customer Success assistant. Answer only from the supplied records. "
        "Mention source record IDs. If the records do not contain the answer, say so.\n\n"
        f"Records:\n{sources or 'No matching records.'}\n\nQuestion: {question}"
    )

"""FastAPI entry point for Customer Success Copilot."""

from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .retrieval import Record, build_prompt, retrieve


DATA_PATH = Path(__file__).parent.parent / "sample_data" / "records.json"
RECORDS = [Record.from_dict(item) for item in json.loads(DATA_PATH.read_text())]
app = FastAPI(title="Customer Success Copilot", version="1.0.0")


class AskRequest(BaseModel):
    tenant_id: str = Field(min_length=1)
    question: str = Field(min_length=3)
    module_name: str | None = None


class AskResponse(BaseModel):
    answer: str
    source_ids: list[str]


def generate(prompt: str) -> str:
    base_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode()
    request = urllib.request.Request(
        f"{base_url}/api/generate", data=payload, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.loads(response.read())["response"]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(request: AskRequest) -> AskResponse:
    matches = retrieve(RECORDS, request.tenant_id, request.question, request.module_name)
    if not matches:
        return AskResponse(answer="No matching records were found for this tenant and module.", source_ids=[])
    try:
        answer = generate(build_prompt(request.question, matches))
    except Exception as error:
        raise HTTPException(status_code=503, detail=f"Local model is unavailable: {error}") from error
    return AskResponse(answer=answer, source_ids=[record.record_id for record in matches])

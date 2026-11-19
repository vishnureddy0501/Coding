"""Command-line runner for local Ollama evaluations."""

from __future__ import annotations

import argparse
import json
import os
import urllib.request
from pathlib import Path

from .scoring import evaluate_answer


def generate(prompt: str) -> str:
    base_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    payload = json.dumps({"model": model, "prompt": prompt, "stream": False}).encode()
    request = urllib.request.Request(
        f"{base_url}/api/generate", data=payload, headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(request, timeout=90) as response:
        return json.loads(response.read())["response"]


def run(dataset_path: Path) -> dict[str, object]:
    cases = json.loads(dataset_path.read_text())
    results = []
    for case in cases:
        answer = generate(case["prompt"])
        score = evaluate_answer(
            answer,
            case.get("required_keywords"),
            case.get("forbidden_phrases"),
            case.get("max_words"),
        )
        results.append({"id": case["id"], "answer": answer, "score": score.to_dict()})
    passed = sum(result["score"]["passed"] for result in results)
    return {"summary": {"total": len(results), "passed": passed, "pass_rate": passed / len(results)}, "results": results}


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate an Ollama model against a JSON dataset.")
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("report.json"))
    args = parser.parse_args()
    report = run(args.dataset)
    args.output.write_text(json.dumps(report, indent=2))
    print(json.dumps(report["summary"], indent=2))


if __name__ == "__main__":
    main()

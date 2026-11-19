# Customer Success Copilot

A local-first assistant for searching Customer Success records and producing grounded summaries with Ollama.

## Use case

Customer Success teams work across objectives, success paths, and action items. This API retrieves only records from the requested tenant and module, then asks a local model to answer from those records.

## Architecture

```mermaid
flowchart LR
    Client --> API[FastAPI]
    API --> Filter[Tenant and module filter]
    Filter --> Retrieve[Local retrieval]
    Retrieve --> Ollama[Ollama]
    Ollama --> API
```

## Features

- tenant-aware retrieval
- module filters for objectives, success paths, and action items
- grounded prompts with source IDs
- local Ollama generation
- sample Customer Success data
- unit tests for isolation and retrieval

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `http://localhost:8000/docs` and call `POST /ask`.

## Example request

```json
{
  "tenant_id": "tenant-1",
  "question": "Which renewal actions are still open?",
  "module_name": "Action Items"
}
```

## Test

```bash
python -m unittest discover -s tests
```

## Production improvements

- replace the JSON store with MongoDB and Elasticsearch
- obtain tenant ID from authenticated context
- add role-based permission filters
- process index updates through Kafka or AWS SQS
- add evaluation cases and observability

## License

MIT

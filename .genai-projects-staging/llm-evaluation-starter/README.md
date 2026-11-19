# LLM Evaluation Starter

A small, local-first evaluation harness for checking whether an LLM produces useful and grounded answers across a repeatable dataset.

## Why evaluation matters

Prompt changes can improve one example and break another. This project stores test cases in JSON, runs them against Ollama, calculates simple quality checks, and writes a report that can be compared over time.

## Included checks

- required keywords
- forbidden phrases
- maximum answer length
- per-case pass or fail result
- aggregate pass rate
- JSON report for CI or review

## Run

Start Ollama and make sure the configured model is available.

```bash
python -m llm_eval.cli --dataset examples/customer_success.json --output report.json
```

Optional environment variables:

```text
OLLAMA_MODEL=llama3.2:3b
OLLAMA_URL=http://localhost:11434
```

## Test

```bash
python -m unittest discover -s tests
```

## Dataset format

Each case contains a prompt plus clear expectations. Keep cases small and based on real product behavior. Do not put secrets or customer data in evaluation files.

## Possible improvements

- semantic similarity scoring
- LLM-as-a-judge with a separate model
- retrieval citation checks
- latency and token tracking
- baseline comparison in CI

## License

MIT

# LangChain: A Simple Local Learning Guide

This folder teaches the LangChain concepts needed to build useful LLM applications, RAG systems,
and small agents. It uses local Ollama models, so no paid API key is required.

The notes are intentionally ordered and avoid covering every LangChain feature.

## Read in This Order

| Order | Guide | Outcome |
|---|---|---|
| Start | [Generative AI Terminologies](./0.aiterms.md) | Build a searchable vocabulary checklist |
| 0 | [Learning Plan](./0.plan.md) | Know what to learn, build, and skip |
| 1 | [LangChain Basics](./1.langchain-basics.md) | Understand models, messages, and application flow |
| 2 | [Prompts, Output, and LCEL](./2.prompts-output-and-lcel.md) | Build predictable chains |
| 3 | [Memory](./3.memory.md) | Add safe, bounded conversation history |
| 4 | [Documents and RAG](./4.documents-and-rag.md) | Build local semantic search and grounded answers |
| 5 | [Tools and Agents](./5.tools-and-agents.md) | Build a small agent with safe tools |

Use the [Local Memory Chatbot](./basic-project/README.md) after the first three chapters to run a
React and FastAPI chatbot with recent history and automatic summary compaction.

## Local Stack

```text
Python
LangChain
Ollama
Qwen chat model
EmbeddingGemma embedding model
InMemoryVectorStore for learning
```

The project keeps model creation behind a factory, so a different local or paid provider can be
added later without rewriting the application services.

## What This Guide Focuses On

- chat models and messages;
- prompt templates and structured output;
- LCEL sequences, passthrough, and parallel execution;
- bounded conversation memory;
- documents, splitting, embeddings, and vector stores;
- deterministic RAG with sources;
- tools, agents, authorization, and human approval;
- simple production boundaries.

## What Is Deliberately Left Out

- paid provider setup;
- multi-agent systems;
- custom LangGraph workflows;
- advanced reranking;
- long-term autonomous memory;
- large lists of integrations;
- legacy LangChain APIs.

Add those only when a real project requires them.

## Folder Structure

```text
langchain/
├── 0.aiterms.md
├── 0.plan.md
├── 1.langchain-basics.md
├── 2.prompts-output-and-lcel.md
├── 3.memory.md
├── 4.documents-and-rag.md
├── 5.tools-and-agents.md
├── assets/
└── basic-project/
```

## Learning Rule

For every topic:

1. understand the data flow;
2. run the smallest example;
3. change one input and observe the result;
4. add one test;
5. then move to the next topic.


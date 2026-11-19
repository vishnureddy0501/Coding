# Build an AI Agent for a Simple App

This folder teaches one practical idea: start with a normal application, expose a few safe actions as tools, and let an AI model choose when to use them.

We use a small **task-list app** throughout the guide. The existing app can create, list, complete, and delete tasks. We add an agent so a user can write:

> Add “submit expense report” for Friday and show my unfinished tasks.

The agent understands the request, calls the app's existing functions, observes their results, and replies in plain language.

## What Makes It an Agent?

```text
User asks for an outcome
          ↓
Model decides which tool to use
          ↓
Application validates and runs the tool
          ↓
Model observes the result
          ↓
Model continues or gives a final answer
```

The model does not receive direct database access. Your application stays in control of authentication, validation, permissions, and execution.

## Learning Path

1. [Start with a Basic App](./1.core-concepts.md)
2. [Turn App Functions into Tools](./2.daily-workflows.md)
3. [Build the Agent Loop](./3.prompting-and-repository-setup.md)
4. [Add Memory, Safety, and Tests](./4.mcp-skills-and-automations.md)
5. [Build It Step by Step](./5.learning-plan.md)
6. [Handle Human-in-the-Loop Actions](./6.human-in-the-loop-actions.md)
7. [Technologies for Building AI Agents](./7.technologies-for-building-ai-agents.md)

## Example Project

[Local Task Agent](./task-agent/README.md) is the complete React + FastAPI implementation. It uses MongoDB and a free local Ollama model, so no paid API is required.

## Keep the First Version Small

Your first agent needs only:

- one clear job;
- three or four tools;
- one agent loop;
- a tool-call limit;
- input validation;
- a few tests.

Do not begin with multiple agents, long-term memory, a vector database, or many integrations. Add those only after the small version works reliably.

## Final Result

```text
Task app + model + safe tools + agent loop → task-management agent
```

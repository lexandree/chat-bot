# Quickstart: Multilingual graph chatbot MVP

## Purpose

Provide the shortest path to validate the first end-to-end implementation slice
once code is added.

## Prerequisites

- Python 3.11+
- Running Neo4j instance
- Running PostgreSQL instance
- Telegram bot token and target group access
- Curated seed corpus for legal/procedural documents

## Planned implementation layout

```text
src/
├── bot/
├── orchestration/
├── ingestion/
├── retrieval/
├── graph/
├── memory/
├── review/
└── evaluation/

tests/
├── unit/
├── integration/
└── contract/
```

## First-run flow

1. Copy `.env.example` to `.env` and fill Neo4j, PostgreSQL, Telegram, and LLM settings.
2. Create or activate a Python 3.11+ virtual environment.
3. Install dependencies from `pyproject.toml`.
4. Run graph schema bootstrap and seed loading with `python -m ingestion.load_seed_data --fixture tests/fixtures/graph_seed.json`.
5. Load `tests/fixtures/evaluation_cases.json` as the initial benchmark set.
6. Start the chatbot application through `src/bot/main.py`.
7. Send representative multilingual questions in the target group or through a local harness.
8. Confirm answers include citations, safe fallback on uncertainty, and scoped
   memory behavior.

## Embedding Notes

- Use `Query: ` as the prefix for user search inputs.
- Use `Document: ` as the prefix for indexed text content.
- Set `EMBEDDING_VECTOR_DIMENSIONS=1024` for the current Jina retrieval model.
- Set `EMBEDDING_NORMALIZED=true`.
- Keep these prefixes stable across local tests, seed loading, and production
  ingestion to preserve asymmetric retrieval behavior.
- `UserQuery` embeddings are generated with `Query: `.
- Seeded and ingested knowledge content is embedded with `Document: `.
- Use `retrieval.query` / `retrieval.passage` semantics when talking to hosted
  Jina-compatible APIs.
- Prefer running the Jina GGUF model in a dedicated embedding service in
  production, not inside the Telegram bot worker.

## MVP validation checklist

1. Ask a direct legal or procedural question and confirm grounded answer plus
   citation.
2. Ask a colloquial or messy question and confirm the system resolves the intended
   topic or requests clarification.
3. Ask a follow-up question as the same user and confirm scoped memory helps.
4. Run `/compress` and `/delete` and confirm memory behavior changes accordingly.
5. Import a candidate community claim, review it, and confirm only verified claims
   appear as trusted support.
6. Run the evaluation set and confirm baseline metrics align with `spec.md`.
7. Update `AGENTS.md` once the runnable slice and commands are stable.

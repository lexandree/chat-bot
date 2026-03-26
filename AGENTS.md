# Repository Guidelines

## Project Structure & Module Organization
This repository is currently a document-first research workspace. The root contains the primary Markdown artifacts:

- `external_research.md`: cleaned external research summary
- `external_research_raw.md`: raw source transcript and notes
- `research_multihop_reasoning.md`: focused technical research on knowledge graphs and reasoning
- `jina_embeddings_playbook.md`: final Jina embeddings decisions, runtime contract, and benchmark conclusions
- `neo4j_playbook.md`: final Neo4j graph and vector-store operational guidance
- `operations_checklist.md`: short operational preflight checklist for similar projects

Use the repository root for top-level research notes. Production code now lives in
`src/`, while automated checks and fixtures live in `tests/`.

## Build, Test, and Development Commands
The current runnable slice uses Python tooling. Core validation commands are:

- `python -m compileall src tests`: verify modules import and compile
- `python -m tests.run_tests`: lightweight local test fallback when `pytest` is unavailable
- `python -m ingestion.load_seed_data --fixture tests/fixtures/graph_seed.json`: load seed graph data into Neo4j
- `PYTHONPATH=src python -m evaluation.run_embedding_benchmark --fixture tests/fixtures/embedding_benchmark_cases.json --top-k 3`: run the multilingual embedding retrieval sanity benchmark
- `pytest`: preferred test runner when installed
- `git diff --stat`: review the scope of changes before committing

The application entrypoint is `src/bot/main.py`. Environment variables are defined
in `.env.example`.
Set `ENABLE_EMBEDDING_ROUTER=true` to activate the runtime embedding router in
real environments. The default remains off so the local test slice does not
depend on live network services.
For this repository's current dev setup, do not start `llama-server` locally on
the dev machine. The local Jina embedding runtime is hosted on another machine
and exposed here through reverse SSH on `127.0.0.1:18080`.
Embedding usage is asymmetric and fixed by contract:
- `Query: ` prefix for search requests
- `Document: ` prefix for indexed text
Use `Query: ` for `UserQuery` vectors and `Document: ` for seeded or ingested
knowledge content.
Embedding vector size is parameterized through `EMBEDDING_VECTOR_DIMENSIONS`
and currently defaults to `1024`.
Set `EMBEDDING_NORMALIZED=true` for the Jina retrieval contract.
For production, keep the Jina GGUF runtime in a dedicated embedding-service
contour rather than inside the Telegram bot process, so model lifecycle,
memory pressure, and warmup/restart behavior stay isolated.
For the LLM path, keep request queueing co-located with the single runtime in
`001`. Do not add a separate dispatcher service until there is more than one
runtime or a real need to manage paid external capacity.
For `002`, embedding routing is asymmetric:
- user-facing query embeddings: `prefer_local_with_api_failover`
- ingestion, seed loading, and reindex: `local_only`
Record the effective backend for user-query embeddings and fail fast if a
graph-write workflow cannot reach the local backend.

## Coding Style & Naming Conventions
Write documentation in clear, concise Markdown with sentence-case prose and descriptive headings. Keep filenames lowercase with underscores, following the existing pattern such as `external_research.md`.

Prefer short sections, direct bullets, and explicit source/date notes where relevant. For new research files, use names that describe the topic rather than generic labels like `notes.md`.

## Testing Guidelines
For Markdown-only contributions, test by checking structure, links, and factual consistency across related files. Re-read headings, code fences, and lists in preview before opening a PR.

Application code should include matching tests in `tests/unit/`,
`tests/integration/`, or `tests/contract/`. Keep test filenames aligned with the
target module name.

## Commit & Pull Request Guidelines
The current history uses short, imperative commit subjects, for example `Initial commit from Specify template`. Follow that style: `Add Neo4j research summary`, `Refine AGENTS guide`.

Pull requests should include:

- a brief description of what changed
- the reason for the update
- links to relevant issues or source material
- screenshots only when rendering or UI output is affected

## Git Workflow

Use stage-specific branches for feature work rather than committing directly on
`main`.

- `main`: integrated state only
- `001-...`, `002-...`, `003-...`: feature or stage branches created from `main`
- `specify-template-base`: preserved template baseline

Recommended flow for new work:

- create a branch from `main`, for example `git checkout -b 003-some-feature`
- complete the corresponding spec/plan/tasks cycle on that branch
- merge the branch back into `main` when the stage is integrated
- add a stage tag such as `stage-003` after the integrated state is stable

## Contributor Notes
Do not overwrite raw research when producing cleaned summaries. Preserve source transcripts separately, and add derived summaries as new files or clearly marked revisions.

## Active Technologies
- Python 3.11+ (001-graph-chatbot-mvp)
- Neo4j for graph knowledge and retrieval context; PostgreSQL for users, (001-graph-chatbot-mvp)
- `jina-embeddings-v5-text-small-retrieval-GGUF` as the first production embedding target, with `1024`-dimensional normalized vectors, optional `llama-cpp-python` runtime, and hash fallback for local tests (001-graph-chatbot-mvp)
- Neo4j for graph content, embeddings, and `EmbeddingProfile`; (002-embedding-runtime-integration)

## Recent Changes
- 001-graph-chatbot-mvp: Added Python 3.11+
- 001-graph-chatbot-mvp: Added `src/` application skeleton, graph/memory/review services, and test scaffolding

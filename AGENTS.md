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
Do not depend on `neo4j-mcp` for normal development work. In this repository it
is optional developer tooling only, and current Codex sandbox/network isolation
can prevent it from reaching AuraDB or locally forwarded helper processes.
Treat the direct Neo4j driver and Aura HTTP `query/v2` as the canonical access
paths.
If Neo4j connectivity fails during startup or tool use, first tell the user
that the AuraDB instance may be paused due to inactivity and ask them to open
the Neo4j browser console and resume/start the database before continuing
diagnosis.
The Codex launcher shell should still source `/tmp/codex_neo4j_env.sh` before
starting Codex so direct driver- and CLI-based workflows inherit the same
`NEO4J_*` environment variables in that bash session.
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
For `003`, bulk knowledge enrichment is legal-first and review-gated:
- source families for the first slice:
  - `law`
  - `official_guidance`
- runtime contour default:
  - `operator_managed`
- operator-managed contour assumptions:
  - open-weights LLM on a remote Colab-style or Kaggle-style GPU runtime
  - embeddings through the local Jina-compatible `llama-server` path
- managed-paid contour remains supported, but it is not the primary iterative
  debugging path for the first slice
For `003` bulk runs, record:
- runtime contour
- effective LLM backend
- effective embedding backend
- extraction-policy version
- processed/skipped/failed counts
Keep `003` validation on the dedicated fixture
`tests/fixtures/legal_enrichment_validation_cases.json` and treat
`run_validation_cycle()` in `src/bot/main.py` as the current application-level
entrypoint for baseline-vs-enriched comparison.
For legal source import preparation, use
`python -m ingestion.legal_xml_import --manifest tests/fixtures/legal_xml_import_manifest.json`
to build a normalized preview corpus from `gesetze-im-internet` style XML files.
Store real legal XML inputs under `data/legal_xml/` and generated preview JSON
under `data/import_preview/`. The expected first-slice filenames are:
- `data/legal_xml/AufenthG.xml`
- `data/legal_xml/AsylG.xml`
- `data/legal_xml/BeschV.xml`
If only part of the corpus is present, the importer should report the remaining
laws as missing inputs rather than failing the whole preview.
For local graph `load-test-delete` checks on the normalized legal corpus, use:
- `PYTHONPATH=src python -m ingestion.load_legal_preview --mode load`
- `PYTHONPATH=src python -m ingestion.load_legal_preview --mode verify`
- `PYTHONPATH=src python -m ingestion.load_legal_preview --mode delete`
Optionally repeat `--law-code AufenthG` / `AsylG` / `BeschV` to limit the
operation to one law.
The legal preview loader now writes embeddings for both `SourceDocument` and
`SourceFragment` through the local-only Jina-compatible path and should fail
fast if that path is unavailable.
For operator-managed Colab/Kaggle runs that need the same home-GPU Jina path,
use a relay-host pattern:
- home GPU host runs `llama-server` on `127.0.0.1:18080`
- home GPU host opens a reverse SSH tunnel to a reachable relay host
- the Colab/Kaggle notebook opens a local forward to that relay and sets
  `LLAMA_SERVER_URL=http://127.0.0.1:18080/v1/embeddings`
For `003` candidate knowledge:
- keep all new candidates in `pending` review state by default
- create review tasks before moderator action
- allow only `approved` candidates into trusted answer support
Treat embeddings and LLM outputs differently:
- embeddings are expected to be contract-equivalent across approved backends if
  they preserve the validated profile, dimension, normalization, and `Query: `
  / `Document: ` semantics
- LLM outputs are not expected to be identical across runs or providers, even
  for the same nominal model family
For LLM-backed extraction, summarization, or enrichment, treat source texts as
the source of truth. Model outputs are candidate interpretations that must stay
grounded in cited input text and remain reviewable.
When recording LLM-derived artifacts, prefer storing the effective backend,
model identifier, and prompt or extraction-policy version alongside the output.
For `004`, treat the structural legal graph baseline as the minimum comparison
point before semantic extraction.
For `004` proposition extraction:
- keep proposition candidates in `pending` review state by default
- reject structurally invalid outputs
- flag weakly grounded outputs and keep them untrusted
- isolate ambiguous or duplicate outputs and keep them auditable
- create review tasks for persisted proposition candidates
- allow only approved, non-flagged, non-isolated proposition candidates into
  trusted answer support
For `004` runtime contours:
- operator-managed notebook execution is the canonical full-corpus path
- managed paid APIs are bounded smoke or fixture paths in the first slice
- keep `LEGAL_MANAGED_SMOKE_LIMIT` enforced for the managed contour
- preserve one proposition output contract across contours even when model
  outputs differ
The current application-level semantic validation entrypoint is
`run_legal_semantic_validation_cycle()` in `src/bot/main.py`.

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
- for repeated `speckit-*` iterations, use git-visible checkpoints and follow
  [spec_kit_git_playbook.md](/home/admin2/chat_bot/spec_kit_git_playbook.md)
  because setup/init scripts may overwrite generated artifacts

## Contributor Notes
Do not overwrite raw research when producing cleaned summaries. Preserve source transcripts separately, and add derived summaries as new files or clearly marked revisions.

## Active Technologies
- Python 3.11+ (001-graph-chatbot-mvp)
- Neo4j for graph knowledge and retrieval context; PostgreSQL for users, (001-graph-chatbot-mvp)
- `jina-embeddings-v5-text-small-retrieval-GGUF` as the first production embedding target, with `1024`-dimensional normalized vectors, optional `llama-cpp-python` runtime, and hash fallback for local tests (001-graph-chatbot-mvp)
- Neo4j for graph content, embeddings, and `EmbeddingProfile`; (002-embedding-runtime-integration)
- Neo4j for graph content and reviewable knowledge candidates; local (003-bulk-knowledge-enrichment)
- Neo4j for structural legal nodes, typed legal edges, proposition (004-llm-legal-extraction)

## Recent Changes
- 001-graph-chatbot-mvp: Added Python 3.11+
- 001-graph-chatbot-mvp: Added `src/` application skeleton, graph/memory/review services, and test scaffolding
- 003-bulk-knowledge-enrichment: Added legal-first bulk source ingestion,
  reviewable candidate entities and claims, runtime-contour metadata capture,
  and baseline-vs-enriched validation fixtures
- 004-llm-legal-extraction: Added structural legal baseline resolution,
  proposition extraction scaffolding, contour-aware semantic validation, and
  review-gated proposition candidates

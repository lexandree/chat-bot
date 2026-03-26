# Implementation Plan: Multilingual graph chatbot MVP

**Branch**: `001-graph-chatbot-mvp` | **Date**: 2026-03-21 | **Spec**: [spec.md](/home/admin2/chat_bot/specs/001-graph-chatbot-mvp/spec.md)
**Input**: Feature specification from `/specs/001-graph-chatbot-mvp/spec.md`

**Note**: This plan defines the first end-to-end implementation slice for the
graph-first Telegram chatbot, including research outputs, architecture, contracts,
and delivery phases.

## Summary

Build the first production-oriented slice of a multilingual Telegram chatbot for
legal and bureaucratic assistance. The MVP will ingest curated knowledge sources,
store canonical domain knowledge in Neo4j, keep transactional and user/session
state in SQL storage, retrieve multilingual evidence through a hybrid graph-aware
pipeline, and return grounded answers with citations, clarification fallback, and
controlled per-user memory. The output of this planning phase is a concrete design
package: implementation plan, research decisions, data model, interface contracts,
and a quickstart for the first working slice.

## Technical Context

**Work Type**: Mixed research, architecture, and implementation planning  
**Primary Artifacts**: Markdown docs, Python application code, graph schema,
transactional schema, retrieval/evaluation workflows  
**Language/Version**: Python 3.11+  
**Dependencies**: `aiogram`, `neo4j`, `SQLAlchemy`, `alembic`, `pydantic`,
`sentence-transformers`, `llama-cpp-python`, `jina-embeddings-v5`, LLM provider SDK, `pytest`  
**Storage**: Neo4j for graph knowledge and retrieval context; PostgreSQL for users,
sessions, memory metadata, moderation/review workflow; local files/object storage
for raw ingested artifacts  
**Validation**: document consistency review, unit tests for core services, contract
tests for retrieval and moderation flows, integration tests for Telegram user
journeys, manual walkthrough with evaluation questions  
**Target Environment**: Linux server deployment for a Telegram bot with background
ingestion/evaluation jobs  
**Constraints**: multilingual input (`uk`, `ru`, `de`, mixed language), noisy chat
text, legally sensitive domain, provenance required for substantive claims,
reviewable trust states, repository remains document-first until code lands  
**Scale/Scope**: first deliverable supports one primary refugee-support chat
context in Germany, a curated corpus for high-frequency benefit/procedure/authority
questions, imported selected chat evidence, reviewer-controlled trust promotion,
and 30+ evaluation questions

**Embedding Contract**: Retrieval embeddings use explicit prefixes: `Query: ` for
user search inputs and `Document: ` for indexed text content. Vectors are kept
normalized. Embedding vector dimensionality is configuration-driven and defaults
to `1024` for the selected Jina retrieval model. `XXS` variants are not allowed
in this project. The validated local options are `Q8` and `F16`, with `Q8` the
preferred local baseline. The selected Jina retrieval model uses
`retrieval.query` / `retrieval.passage` semantics. Production deployment should
isolate the Jina GGUF runtime
behind a dedicated embedding-service contour instead of loading it inside the bot
process.
For `001`, embedding metadata stays lightweight on graph nodes:
`embedding_v1`, `embedding_updated_at`, and `embedding_profile_id`. The full
contract is stored separately as an `EmbeddingProfile`, instead of duplicating
provider/model/variant metadata on every node.

**LLM Runtime Contract**: For `001`, request queueing stays co-located with the
single LLM runtime rather than in a separate dispatcher service. The local queue
must prioritize live Telegram requests ahead of internal GraphRAG work and
background processing. A separate dispatcher is deferred until later scale stages
with multiple runtimes or paid external capacity.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] Work is placed in the correct location for a document-first repository
      (`specs/001-graph-chatbot-mvp/` for planning artifacts; future code remains
      planned for dedicated directories such as `src/` and `tests/`).
- [x] Graph-model impact is defined: canonical legal/procedural entities,
      user-query mapping, provenance nodes, review states, and explicit ownership
      split between Neo4j and PostgreSQL are documented.
- [x] Source material, freshness dates, and traceability requirements are defined
      via root research artifacts and preserved in research decisions.
- [x] Assumptions, open questions, and inferred decisions are captured explicitly
      in the feature spec and resolved in `research.md` where planning choices are
      required.
- [x] Layer boundaries are respected between Telegram handlers, orchestration,
      graph storage, and transactional storage.
- [x] Validation is proportional to the artifact type and documented before work
      begins.
- [x] Related guidance files that may need sync updates have been identified:
      `AGENTS.md`, `.specify/memory/constitution.md`, and future agent context.

## Project Structure

### Documentation (this workstream)

```text
specs/001-graph-chatbot-mvp/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── telegram_chat_contract.md
│   └── review_queue_contract.md
└── tasks.md
```

### Repository Layout

```text
./
├── external_research.md
├── external_research_raw.md
├── research_multihop_reasoning.md
├── jina_embeddings_playbook.md
├── neo4j_playbook.md
├── operations_checklist.md
├── specs/001-graph-chatbot-mvp/
├── src/
│   ├── bot/
│   ├── orchestration/
│   ├── ingestion/
│   ├── retrieval/
│   ├── graph/
│   ├── memory/
│   ├── review/
│   └── evaluation/
└── tests/
    ├── unit/
    ├── integration/
    └── contract/
```

**Structure Decision**: Keep research and planning artifacts in the repository
root and `specs/001-graph-chatbot-mvp/`. When implementation starts, create a
single Python application under `src/` with bounded modules by system contour,
and place automated tests in `tests/`.

**Documentation Sync Point**: Update `AGENTS.md` immediately after the first
stable runnable `US1` slice is working and validated, so the documented structure,
commands, and environment requirements match real implementation rather than
planned scaffolding.

## Phase Plan

### Phase 0: Foundations and ingestion baseline

1. Establish the canonical graph schema and SQL support schema.
2. Implement curated document ingestion with provenance capture.
3. Implement multilingual retrieval baseline over canonical graph-backed content.
4. Add evaluation dataset and first 30+ representative questions.

### Phase 1: Chatbot answer loop

1. Implement Telegram message intake and access scoping.
2. Build answer orchestration: retrieve, expand subgraph, synthesize, cite.
3. Add clarification fallback when grounding confidence is insufficient.
4. Add user memory read/write flow with scoped retention controls.
5. Update `AGENTS.md` after the first stable runnable chatbot slice is validated.

### Phase 2: Review and trust controls

1. Import selected chat-derived observations as unverified claims.
2. Add reviewer workflow to approve, reject, or deprecate claims.
3. Ensure answer generation excludes unverified claims from trusted support.
4. Add evaluation coverage for trust-state behavior and memory deletion.

### Phase 3: Quality and retrieval improvements

1. Add BM25 or lexical reranking beside semantic retrieval.
2. Improve colloquial and cross-language intent mapping.
3. Introduce noisy-text robustness checks and retrieval regression tests.
4. Prepare versioned embedding fields and index strategy for later experiments.
5. Add approved external informational source ingestion in the next version, not
   in the `001` MVP scope.

## Complexity Tracking

No constitution violations require justification at planning time.

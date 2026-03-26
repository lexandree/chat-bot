# Implementation Plan: Embedding runtime integration and safe reindex

**Branch**: `002-embedding-runtime-integration` | **Date**: 2026-03-25 | **Spec**: [spec.md](/home/admin2/chat_bot/specs/002-embedding-runtime-integration/spec.md)
**Input**: Feature specification from `/specs/002-embedding-runtime-integration/spec.md`

**Note**: This plan defines the technical slice that turns the validated Jina
embedding contract into a reusable runtime abstraction, profile-aware ingestion
flow, and safe reindex workflow for Neo4j-backed retrieval.

## Summary

Build the second infrastructure-oriented slice of the graph chatbot by
introducing managed local-first routing for user query embeddings,
profile-aware embedding writes, and a safe local-only reindex workflow. The
work preserves the already validated Jina retrieval contract and Neo4j
vector-store model while making interactive failover and bulk graph updates
operationally repeatable across hosted API and local GPU runtime modes.

## Technical Context

**Work Type**: Mixed research, architecture, and implementation planning  
**Primary Artifacts**: Markdown docs, Python application code, graph schema,
ingestion and reindex workflows, operational scripts  
**Language/Version**: Python 3.11+  
**Dependencies**: `neo4j`, `requests`, `pytest`, local `llama-server`, hosted
Jina API, existing application settings layer  
**Storage**: Neo4j for graph content, embeddings, and `EmbeddingProfile`; a
local file-backed operational state store for resumable reindex bookkeeping;
local files for fixtures and operational outputs  
**Validation**: document consistency review, unit tests for backend selection and
profile rules, contract tests for ingestion/reindex behavior, manual local
walkthrough against `llama-server`, manual Neo4j verification queries  
**Target Environment**: Linux development and deployment environments with AuraDB
or comparable Neo4j, plus optional local GPU runtime for nightly bulk jobs  
**Constraints**: no silent fallback for ingestion, seed loading, reindex, or
graph-write workflows; user-query failover must be policy-driven and explicit,
preserve `Query: ` and `Document: ` semantics, preserve normalized
`1024`-dimensional vectors, forbid `XXS`, avoid mixing profiles in one active
retrieval path, repository remains spec-driven  
**Scale/Scope**: one embedding contract, two runtime backends, one active profile
per retrieval path, local-first failover for user-facing query embeddings, and
local-only ingestion/reindex workflows for the existing chatbot data contours

**Embedding Runtime Contract**: The active retrieval contract remains:
`Query: ` for query text, `Document: ` for indexed text, normalized vectors, and
`1024` dimensions. The supported runtime modes are hosted Jina API and local
Jina `llama-server`. User-facing query embeddings use a managed
`prefer_local_with_api_failover` policy. Ingestion, seed loading, and reindex
remain `local_only`. `Q8` is the default local profile, `F16` is fallback or
comparison only, and `XXS` is forbidden.

**Graph Write Contract**: Neo4j remains both graph store and vector store.
Embedded nodes store only `embedding_v1`, `embedding_updated_at`, and
`embedding_profile_id`, while the full contract is represented by a separate
`EmbeddingProfile`. Large vector writes should use a direct driver or Aura
`query/v2`, not MCP as the primary write path.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] Work is placed in the correct location for a document-first repository
      (`specs/002-embedding-runtime-integration/` for planning artifacts; code
      remains under `src/` and tests under `tests/`).
- [x] Graph-model impact is defined: embedded node metadata, `EmbeddingProfile`,
      profile-consistent vector indexes, and ownership split between Neo4j and
      operational state storage are documented.
- [x] Source material, freshness dates, and traceability requirements are defined
      through local comparison artifacts and operational playbooks.
- [x] Assumptions, open questions, and inferred decisions are captured explicitly.
- [x] Layer boundaries are respected between orchestration, embedding runtime,
      graph persistence, and operational bookkeeping.
- [x] Validation is proportional to the artifact type and documented before work
      begins.
- [x] Related guidance files that may need sync updates have been identified:
      `AGENTS.md`, Jina and Neo4j playbooks, and agent context.

## Project Structure

### Documentation (this workstream)

```text
specs/002-embedding-runtime-integration/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── embedding_backend_contract.md
│   └── reindex_job_contract.md
└── tasks.md
```

### Repository Layout

```text
./
├── jina_embeddings_playbook.md
├── neo4j_playbook.md
├── operations_checklist.md
├── specs/002-embedding-runtime-integration/
├── src/
│   ├── retrieval/
│   ├── ingestion/
│   ├── graph/
│   └── evaluation/
└── tests/
    ├── unit/
    ├── integration/
    └── contract/
```

**Structure Decision**: Keep the new planning artifacts under
`specs/002-embedding-runtime-integration/` and evolve the existing Python
application under `src/` instead of introducing a parallel runtime tree. Reuse
the root playbooks as evidence and operator guidance.

## Phase Plan

### Phase 0: Research and contract consolidation

1. Lock the supported embedding backend modes and failure rules.
2. Lock the safe Neo4j write path for large vectors.
3. Lock the operational role split between managed interactive failover and
   local-only graph-write workflows.
4. Lock the first implementation to a file-backed resume state store outside the
   domain graph.

### Phase 1: Design and integration shape

1. Extend the graph data model for explicit `EmbeddingProfile` usage in runtime
   flows.
2. Define backend, failover, and reindex interface contracts.
3. Design a profile-aware local-only ingestion write path.
4. Define reindex selection, skip-current, dry-run, resume behavior, and the
   "fully current" threshold for a node family.

### Phase 2: Implementation sequencing

1. Add backend abstraction, health policy, and config validation.
2. Integrate the abstraction into user-query routing plus explicit local-only
   enforcement for ingestion and seed loading.
3. Add safe reindex workflow with reporting and resume behavior.
4. Add tests and validation queries for profile consistency.

## Complexity Tracking

No constitution violations require justification at planning time.

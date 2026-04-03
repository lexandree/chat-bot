# Implementation Plan: Bulk knowledge enrichment

**Branch**: `003-bulk-knowledge-enrichment` | **Date**: 2026-04-02 | **Spec**: [spec.md](/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/spec.md)
**Input**: Feature specification from `/specs/003-bulk-knowledge-enrichment/spec.md`

**Note**: This plan defines the first source-grounded bulk enrichment slice for
the chatbot, with the first implementation deliberately structured as a bounded
legal-first vertical validation rather than an extraction-only pipeline.

## Summary

Build the third implementation slice of the graph chatbot by introducing a bulk
knowledge enrichment workflow that processes laws and official guidance pages
into reviewable graph candidates, records runtime and policy metadata, and
validates the concept through a fixed question set and baseline-vs-enriched
answer comparison. The first slice is explicitly designed to prove or disprove
the enrichment approach before the project expands into more ambiguous source
classes such as court explanations or community-derived material.

## Technical Context

**Work Type**: Mixed research, architecture, and implementation planning  
**Primary Artifacts**: Markdown docs, Python application code, ingestion and
evaluation workflows, graph schema extensions, fixtures, reviewable run outputs  
**Language/Version**: Python 3.11+  
**Dependencies**: `neo4j`, `pytest`, existing ingestion/retrieval/evaluation
modules, managed paid LLM provider SDKs or HTTP clients, operator-managed
open-weights LLM runtime paths, hosted Jina API, local Jina `llama-server`, and
the existing settings and review-state layers  
**Storage**: Neo4j for graph content and reviewable knowledge candidates; local
files for source corpora, batch-run state, fixtures, and evaluation outputs  
**Validation**: document consistency review, unit tests for run metadata and
schema handling, integration tests for bulk enrichment and review visibility,
manual walkthrough of one bounded legal corpus, baseline-vs-enriched evaluation
on a fixed question set  
**Target Environment**: Linux development and deployment environments with AuraDB
or comparable Neo4j, plus both managed paid and operator-managed runtime paths
available for batch work  
**Constraints**: first slice must prioritize laws and official guidance pages,
not chat/group text; source text remains the truth boundary; review remains
mandatory before trust promotion; embeddings must stay contract-compatible;
LLM outputs are allowed to vary across runtime paths; first slice must produce a
clear go/no-go signal rather than only a larger graph  
**Scale/Scope**: one bounded Germany-focused legal-first corpus for foreigners
across multiple residence and benefit statuses, one minimum candidate schema of
entities plus claims, one fixed project-local manually curated validation
question set, one baseline comparison, and one end-to-end reviewable enrichment
path that can run through both paid and operator-managed runtimes

**Truth Boundary Contract**: External source texts remain authoritative.
Enrichment outputs are candidate interpretations that must remain linked to
source text, reviewable, and clearly attributable to a run, model, and policy
version. Trusted answer support must continue to depend on provenance and review
state rather than on raw model output alone.

**Validation Slice Contract**: The first `003` slice must run end to end over a
bounded legal-first corpus and answer set. It must produce both reviewable
knowledge outputs and answer-level evidence comparing enriched behavior to a
baseline without the new enrichment artifacts. The first slice uses a
project-local manually curated validation set.

**Runtime Contours**: Planning for `003` treats two runtime contours as
first-class operational options for the same workflow:

- managed paid contour:
  - LLM through an external paid provider
  - embeddings through hosted Jina API where appropriate
- operator-managed contour:
  - LLM through an operator-managed remote GPU runtime such as a Colab-hosted
    open-weights session
  - embeddings through the home-GPU local Jina `llama-server` path already
    established for this repository

The plan preserves one candidate schema, one provenance model, and one review
boundary across both contours even though the concrete runtimes differ.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] Work is placed in the correct location for a document-first repository
      (`specs/003-bulk-knowledge-enrichment/` for planning artifacts; code
      remains under `src/` and tests under `tests/`).
- [x] Graph-model impact is defined: source documents, candidate knowledge,
      run metadata, review visibility, and trust-state boundaries are
      identified.
- [x] Source material, freshness dates, and traceability requirements are
      defined through root playbooks, prior specs, and the legal-first scope.
- [x] Assumptions, open questions, and inferred decisions are captured
      explicitly in the spec and are resolved in `research.md`.
- [x] Layer boundaries are respected between source ingestion, enrichment
      orchestration, graph persistence, evaluation, and review workflows.
- [x] Validation is proportional to the artifact type and documented before work
      begins.
- [x] Related guidance files that may need sync updates have been identified:
      `AGENTS.md`, `operations_checklist.md`, `jina_embeddings_playbook.md`, and
      evaluation fixtures or quickstarts tied to the new slice.

## Project Structure

### Documentation (this workstream)

```text
specs/003-bulk-knowledge-enrichment/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── bulk_enrichment_run_contract.md
│   └── enrichment_validation_contract.md
└── tasks.md
```

### Repository Layout

```text
./
├── AGENTS.md
├── jina_embeddings_playbook.md
├── neo4j_playbook.md
├── operations_checklist.md
├── specs/003-bulk-knowledge-enrichment/
├── src/
│   ├── ingestion/
│   ├── retrieval/
│   ├── graph/
│   ├── review/
│   └── evaluation/
└── tests/
    ├── unit/
    ├── integration/
    └── contract/
```

**Structure Decision**: Keep the new planning artifacts under
`specs/003-bulk-knowledge-enrichment/` and evolve the existing Python
application in place. Reuse the current ingestion, graph, review, and
evaluation contours rather than introducing a separate bulk-processing service
for the first slice.

## Slice 1 Goal

The first deliverable of `003` is a bounded legal-first vertical slice:

1. select a small corpus of laws plus official guidance pages
2. keep the corpus Germany-focused for foreigners across multiple residence and
   benefit statuses
3. transform that corpus into reviewable knowledge candidates using entities
   plus claims as the minimum schema
4. record run metadata and policy versions
5. evaluate enriched answer behavior on a fixed project-local manually curated
   question set
6. compare enriched behavior against the same system with the new enrichment
   outputs disabled, where that baseline is available
7. produce a go/no-go conclusion before expanding the concept

This slice is successful only if it improves grounded answer behavior enough to
justify deeper investment in extraction breadth and more ambiguous source
classes.

## Phase Plan

### Phase 0: Research and legal-first scope locking

1. Lock the first source families to laws plus official guidance pages only.
2. Lock the first slice corpus to Germany-focused foreigner-support topics
   across multiple residence and benefit statuses.
3. Define the minimum candidate schema for the first slice as entities plus
   claims.
4. Define the first review boundary and promotion rules for enriched outputs.
5. Confirm the first validation set as a project-local manually curated set.
6. Capture these decisions in `research.md`, including runtime-contour choices,
   baseline strategy, and alternatives rejected for the first slice.

### Phase 1: Data model and contract design

1. Define graph entities and metadata for source documents, enrichment runs,
   candidate entities, candidate claims, and run backend records.
2. Define the run contract for effective backend capture, model identifiers, and
   extraction-policy versioning.
3. Define the validation contract for baseline-vs-enriched comparisons and
   answer-level evidence recording.
4. Define review visibility requirements so reviewers can inspect source text
   and run provenance before promotion.
5. Record the entity design in `data-model.md`.
6. Write external interface contracts under `contracts/`.
7. Write a bounded operator walkthrough in `quickstart.md`.
8. Run `/home/admin2/chat_bot/.specify/scripts/bash/update-agent-context.sh codex`
   after the design artifacts are stable.

### Phase 2: Slice 1 implementation sequencing

1. Implement bounded legal-first source ingestion and chunk preparation.
2. Implement bulk enrichment execution with resumable run state and metadata
   capture.
3. Implement storage of reviewable candidate entities and claims linked to
   source text and run records.
4. Define the fixed project-local manually curated validation question set for
   the selected corpus and store it as a dedicated `003` fixture.
5. Implement baseline-vs-enriched evaluation on the fixed question set.
6. Produce a go/no-go output that summarizes answer-quality impact and review
   cost for the slice.

### Phase 3: Expansion readiness

1. Document what changed in answer quality, review effort, and source coverage.
2. Decide whether to expand next into official guidance breadth, court
   explanations, or broader procedural materials.
3. Defer community-chat and group-derived enrichment until the legal-first slice
   proves stable and worthwhile.

## Complexity Tracking

No constitution violations require justification at planning time.

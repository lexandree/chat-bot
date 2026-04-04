# Implementation Plan: LLM-backed legal extraction

**Branch**: `004-llm-legal-extraction` | **Date**: 2026-04-04 | **Spec**: [spec.md](/home/admin2/chat_bot/specs/004-llm-legal-extraction/spec.md)
**Input**: Feature specification from `/specs/004-llm-legal-extraction/spec.md`

**Note**: This plan defines `004` as two connected slices: first, a structural
legal graph baseline that is stronger than the `003` scaffold; second,
LLM-backed proposition extraction on top of that baseline. Expensive ranking and
graph-intelligence optimizations remain explicitly deferred.

## Summary

Build the fourth implementation slice of the chatbot by adding a structural
legal graph baseline with exact reference resolution, typed legal links,
bounded traversal, and temporal defaults, then layering real LLM-backed
proposition extraction on top of that baseline. The first `004` slice is judged
not against raw `003`, but against this structural legal baseline. It must run
through operator-managed notebook runtimes first, preserve source-grounded
reviewability, and ship with a fixed legal validation harness that can measure
both structural and semantic quality. Managed paid APIs remain a secondary
contour for bounded compatibility checks and later production-facing use, not
the primary first-pass acceptance path.

## Technical Context

**Work Type**: Mixed research, architecture, and implementation planning  
**Primary Artifacts**: Markdown planning docs, Python ingestion and retrieval
code, graph schema extensions, notebook-oriented execution helpers, evaluation
fixtures, reviewable extraction outputs  
**Language/Version**: Python 3.11+  
**Dependencies**: `neo4j`, `pytest`, existing `src/ingestion`,
`src/retrieval`, `src/review`, `src/evaluation` modules, local Jina-compatible
`llama-server`, operator-managed Colab or Kaggle notebook runtime for LLM
extraction, managed paid LLM backend as secondary contour  
**Storage**: Neo4j for structural legal nodes, typed legal edges, proposition
candidates, and run metadata; local files for legal XML corpora, import
previews, validation fixtures, and run reports  
**Validation**: spec consistency review, unit tests for citation parsing and
traversal policy, integration tests for structural lookup and proposition
reviewability, notebook walkthrough on the legal XML corpus, fixed legal
validation set with structural and semantic checks, and bounded managed-contour
smoke validation instead of mandatory full-corpus paid runs  
**Target Environment**: Linux development machines, Colab or Kaggle notebooks,
AuraDB or equivalent Neo4j, home-GPU embedding runtime reachable through relay
host forwarding  
**Constraints**: the baseline must resolve exact legal references before any
LLM semantics are considered; all LLM outputs remain reviewable and untrusted by
default; online traversal must stay bounded by depth, relation whitelist, and
fanout; the first slice must not depend on learning-to-rank, cross-encoder
reranking, hypothetical question nodes, or heavy online GDS; `003` embedding
contract remains unchanged; scarce paid-token budgets must not gate first-slice
completion  
**Scale/Scope**: the currently loaded legal XML corpus, first structural support
for direct section cites plus amendment or version links plus exception or
condition references, one minimum proposition output contract, one notebook-first
operator path, one bounded managed-API smoke path, one fixed legal validation
set, and one baseline-vs-enriched comparison against the structural legal graph
baseline

**Structural Baseline Contract**: `004` does not start from a blank graph. It
starts from a structural legal baseline that must resolve exact section
references, preserve legal hierarchy, type explicit legal links, and apply a
bounded traversal policy. This baseline is the comparison point for LLM-backed
semantic enrichment.

**Semantic Enrichment Contract**: The minimum LLM extraction output is
proposition text plus proposition type plus supporting citations plus structural
parent references. This keeps the first semantic slice reviewable without
requiring a full legal ontology from day one.

**Temporal Contract**: The first `004` slice resolves to the current version of
a norm by default and supports `as-of` resolution when a relevant date is
provided by the user or evaluation case.

**Deferred Optimization Contract**: Learning-to-rank, cross-encoder reranking,
hypothetical question nodes, and heavy online GDS traversal are explicitly
deferred. The first slice must be good enough to measure without them.

**Runtime Contour Contract**: `004` must carry two contours in parallel:
- operator-managed notebook execution is the canonical first-pass development,
  debugging, and full-corpus evaluation path
- managed paid APIs remain schema-compatible and production-relevant, but are
  validated with bounded smoke or fixture runs until there is a reason to spend
  larger token budgets

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- [x] Work is placed in the correct location for a document-first repository
      (`specs/004-llm-legal-extraction/` for planning artifacts; code remains in
      `src/`, tests in `tests/`).
- [x] Graph-model impact is defined: structural legal nodes, typed legal edges,
      proposition candidates, traversal policy, temporal fields, and review
      states are all identified.
- [x] Source material, freshness dates, and traceability requirements are
      defined through local legal XML corpora, `external_research2_meta.md`,
      and the existing embedding and operations playbooks.
- [x] Assumptions, clarifications, and deferred items are captured explicitly in
      the spec and will be resolved into design artifacts.
- [x] Layer boundaries are respected between notebook entrypoints, LLM
      orchestration, structural graph persistence, retrieval logic, and review
      gating.
- [x] Validation is proportional to the artifact type and documented before work
      begins.
- [x] Related guidance files that may need sync updates have been identified:
      `AGENTS.md`, `operations_checklist.md`, `jina_embeddings_playbook.md`, and
      future notebook-oriented quickstarts or evaluation fixtures.

## Project Structure

### Documentation (this workstream)

```text
specs/004-llm-legal-extraction/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── legal_structural_baseline_contract.md
│   ├── llm_proposition_extraction_contract.md
│   └── legal_validation_contract.md
└── tasks.md
```

### Repository Layout

```text
./
├── AGENTS.md
├── external_research2_meta.md
├── jina_embeddings_playbook.md
├── operations_checklist.md
├── specs/004-llm-legal-extraction/
├── src/
│   ├── ingestion/
│   ├── retrieval/
│   ├── review/
│   ├── evaluation/
│   ├── graph/
│   └── app/
└── tests/
    ├── unit/
    ├── integration/
    └── contract/
```

**Structure Decision**: Keep `004` planning artifacts under
`specs/004-llm-legal-extraction/` and evolve the current Python application in
place. Reuse the existing `003` loading, notebook, review, and embedding paths
instead of introducing a separate extraction service in the first `004` slice.

## Phase Plan

### Phase 0: Research and scope locking

1. Confirm the structural legal baseline as the true `004` comparison point.
2. Lock the mandatory typed legal relations for the first baseline.
3. Lock the bounded online traversal policy for exact references and structural
   expansion.
4. Lock the minimum LLM proposition output contract.
5. Lock the default temporal behavior for norm resolution.
6. Capture these decisions in `research.md`, including what stays deferred.

### Phase 1: Data model and contract design

1. Define structural legal entities:
   - law
   - section or article
   - paragraph
   - fragment
   - proposition candidate
2. Define typed legal edges and temporal/version links.
3. Define the LLM proposition extraction contract and review boundary.
4. Define the structural baseline contract for exact reference resolution and
   bounded traversal.
5. Define the legal validation contract for structural and semantic evaluation.
6. Record the design in `data-model.md`.
7. Write operator-facing `quickstart.md` for notebook-first execution.
8. Define the minimum managed-API smoke-validation path that preserves contract
   compatibility without requiring a full paid-corpus run.
9. Run `/home/admin2/chat_bot/.specify/scripts/bash/update-agent-context.sh codex`
   after the design artifacts are stable.

### Phase 2: Implementation sequencing

1. Implement structural legal hierarchy and exact reference resolution.
2. Implement typed legal citation parsing and temporal/version support.
3. Implement bounded traversal policy for online structural expansion.
4. Implement LLM-backed proposition extraction with the minimum structured
   output contract.
5. Persist reviewable proposition candidates linked to structural legal parents
   and source fragments.
6. Implement fixed validation cases covering:
   - direct section cites
   - amendment/version links
   - exception/condition references
7. Compare:
   - structural legal baseline only
   - structural baseline plus proposition extraction
8. Add a bounded managed-API smoke path that proves contract compatibility on a
   small fixture or sample corpus without requiring full paid evaluation.
9. Decide whether the semantic layer justifies later reranking and GDS work.

### Phase 3: Deferred optimization gate

1. Revisit concept normalization and decompounding depth after the baseline is
   measured.
2. Revisit offline GDS enrichment as optional graph features.
3. Revisit cross-encoder reranking, learning-to-rank, and hypothetical question
   nodes only if the baseline metrics justify extra complexity.

## Complexity Tracking

No constitution violations require justification at planning time.

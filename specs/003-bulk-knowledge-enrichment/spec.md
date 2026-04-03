# Feature Specification: Bulk knowledge enrichment

**Feature Branch**: `003-bulk-knowledge-enrichment`  
**Created**: 2026-04-01  
**Status**: Draft  
**Input**: User description: "Build a bulk knowledge enrichment pipeline for source-grounded extraction, reviewable graph ingestion, and reproducible batch processing across paid and operator-managed runtimes, starting with laws and related sources rather than chat/group data"

## Clarifications

### Session 2026-04-02

- Q: Which related source families should be included in the first legal-first slice alongside laws? → A: Laws + official guidance pages only.
- Q: What is the smallest acceptable candidate schema for the first bulk enrichment slice? → A: Entities + claims only.
- Q: How broad should the first legal-first corpus be? → A: Germany-focused foreigner-support topics across multiple residence and benefit statuses, not refugee-only.
- Q: What baseline should the first slice compare against? → A: The same system with the new enrichment disabled, if a comparable baseline is available for the selected corpus and question set.
- Q: What should the first validation question set be? → A: A project-local manually curated set.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Process a source corpus into reviewable knowledge candidates (Priority: P1)

A maintainer runs a batch workflow over external texts and receives structured,
source-grounded candidate knowledge that can be inspected before it affects user
answers.

**Why this priority**: This is the main value of the stage. Without a reliable
way to turn source texts into reviewable graph candidates at scale, the system
cannot grow its knowledge base efficiently.

**Independent Test**: Can be fully tested by supplying a bounded corpus,
executing one batch run, and verifying that the system produces structured
candidates with source linkage, extraction metadata, and no silent promotion to
trusted knowledge.

**Acceptance Scenarios**:

1. **Given** a prepared batch of laws and related formal source texts, **When**
   the enrichment workflow runs, **Then** it produces structured candidate
   entities and claims linked to the originating source text.
2. **Given** the workflow extracts a candidate knowledge item, **When** the item
   is stored, **Then** it remains reviewable and is not treated as trusted
   support by default.
3. **Given** the workflow cannot ground a candidate in a sufficient source
   fragment, **When** processing completes, **Then** the candidate is rejected,
   flagged, or omitted rather than promoted as a valid fact.

---

### User Story 2 - Run bulk enrichment reproducibly across available runtime paths (Priority: P2)

An operator can execute the same bulk enrichment workflow through either a paid
managed runtime path or an operator-managed runtime path, while still recording
which backends were actually used and keeping outputs auditable.

**Why this priority**: Bulk processing will be operationally constrained by cost
and available hardware. The system needs to support both higher-reliability and
lower-cost execution paths without losing traceability.

**Independent Test**: Can be tested by running the same corpus through two
allowed runtime paths, verifying that both runs complete under the same pipeline
contract, and confirming that the recorded metadata identifies the effective
backend, model, and policy version for each run.

**Acceptance Scenarios**:

1. **Given** an operator selects a managed paid runtime path, **When** a bulk
   enrichment job starts, **Then** the run records the effective LLM and
   embedding backends used for that job.
2. **Given** an operator selects an operator-managed runtime path, **When** the
   same workflow runs, **Then** the system preserves the same output schema,
   provenance requirements, and review boundaries.
3. **Given** a run is interrupted or retried, **When** it resumes or restarts,
   **Then** the system can distinguish already-processed items from remaining
   work without losing auditability.

---

### User Story 3 - Promote only trustworthy enriched knowledge into active use (Priority: P3)

A reviewer examines bulk-extracted candidates, verifies that they are grounded
in the cited sources, and controls whether they become trusted support for
future answers.

**Why this priority**: Bulk extraction increases throughput, but in a sensitive
domain it also increases the volume of possible mistakes. Review and trust-state
control remain essential.

**Independent Test**: Can be tested by generating reviewable candidate
knowledge, approving part of it, rejecting part of it, and verifying that only
approved items become active trusted support.

**Acceptance Scenarios**:

1. **Given** a reviewer opens the output of a bulk enrichment run, **When** they
   inspect a candidate item, **Then** they can see the supporting source text
   and the run metadata that produced it.
2. **Given** a reviewer approves a candidate item, **When** the approval is
   recorded, **Then** the knowledge can participate in future trusted retrieval
   and answer support.
3. **Given** a reviewer rejects or deprecates a candidate item, **When** the
   status changes, **Then** the item remains excluded from trusted support.

---

### User Story 4 - Validate the concept through a bounded end-to-end slice (Priority: P4)

The team runs one legal-first vertical slice end to end and uses a bounded
question set to determine whether bulk enrichment actually improves grounded
answer behavior before expanding the source classes or pipeline complexity.

**Why this priority**: The project should not scale a pipeline that produces
plausible structure but does not improve answer quality or review efficiency in
practice.

**Independent Test**: Can be tested by running one bounded legal corpus through
the first enrichment slice, evaluating the resulting answer behavior on a fixed
question set, and comparing the enriched path to a baseline without the new
enrichment outputs.

**Acceptance Scenarios**:

1. **Given** the first legal-first enrichment slice is implemented, **When** the
   team runs the bounded validation workflow, **Then** the run produces both
   reviewable knowledge outputs and answer-behavior evidence on the selected
   question set.
2. **Given** a suitable public or already-curated question set does not exist,
   **When** the slice is prepared, **Then** the team generates and documents a
   bounded validation question set from the selected legal corpus.
3. **Given** the validation run completes, **When** the results are reviewed,
   **Then** the team can decide whether to continue, reshape, or stop the
   enrichment approach based on observed answer quality and review cost.

### Edge Cases

- What happens when two runtime paths produce different but still plausible
  candidate outputs from the same source text?
- What happens when a source document is partially parsed, duplicated, or split
  across multiple chunks during one batch run?
- What happens when a secondary explanatory source conflicts with the wording or
  scope of the underlying legal text?
- What happens when the LLM output is structurally valid but cites an
  insufficient or weakly relevant source fragment?
- What happens when a bulk run is resumed after the extraction policy or prompt
  version changed?
- What happens when embeddings remain contract-compatible but the LLM runtime
  changes substantially between runs?
- What happens when a reviewer encounters conflicting candidates grounded in
  different sources or extraction runs?
- What happens when the generated validation question set overfits the initial
  legal corpus and gives a false sense of success?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST support bulk processing of external source texts
  into structured, reviewable knowledge candidates.
- **FR-001a**: The first implementation slice of `003` MUST prioritize laws and
  directly related formal sources over chat, group, or community-derived text.
- **FR-002**: The system MUST preserve source provenance for each candidate
  knowledge item produced by the bulk workflow.
- **FR-003**: The system MUST prevent bulk-enriched candidates from becoming
  trusted support by default before review or equivalent trust-state promotion.
- **FR-004**: The system MUST support at least two operational runtime paths for
  bulk enrichment: a managed paid path and an operator-managed path.
- **FR-005**: The system MUST record the effective LLM backend, embedding
  backend, model identifier, and extraction or prompt-policy version for each
  bulk run when those values are available.
- **FR-006**: The system MUST preserve one output schema and one provenance model
  across supported runtime paths for the same enrichment workflow.
- **FR-007**: The system MUST treat source text as the truth boundary for bulk
  enrichment outputs and MUST reject, flag, or isolate candidates that cannot be
  grounded adequately in source material.
- **FR-008**: The system MUST support resumable or restart-safe bulk runs so
  interrupted work can continue without recomputing all completed items.
- **FR-009**: The system MUST report per-run progress and summary information,
  including processed items, skipped items, failed items, and effective
  backends.
- **FR-010**: The system MUST preserve review visibility for bulk-produced
  candidates, including access to the supporting source text and run metadata.
- **FR-011**: The system MUST allow reviewers to approve, reject, or deprecate
  bulk-produced candidates before they influence trusted answer generation.
- **FR-012**: The system MUST treat embedding backends as interchangeable only
  when they remain compatible with the active embedding contract.
- **FR-013**: The system MUST NOT require identical LLM outputs across runs or
  providers so long as outputs remain grounded, structured, and reviewable.
- **FR-014**: The system MUST make it possible to distinguish knowledge produced
  by different batch runs, runtime paths, or extraction-policy versions.
- **FR-015**: The first implementation slice of `003` MUST be executable as a
  bounded end-to-end validation slice, not only as an ingestion-only pipeline.
- **FR-016**: The first implementation slice of `003` MUST include a fixed
  validation question set for testing whether the enriched outputs improve
  grounded answer behavior on the selected legal-first corpus.
- **FR-017**: If no suitable public or already-curated validation question set
  exists for the selected legal-first corpus, the system workflow for `003`
  MUST support generating and storing a bounded project-local question set for
  that validation purpose.
- **FR-018**: The validation workflow for the first slice MUST support comparing
  enriched behavior against a baseline without the new bulk-enrichment outputs.

### Key Entities *(include if feature involves data)*

- **Bulk Enrichment Run**: A tracked batch operation that processes a bounded
  set of source texts through a defined extraction policy and records operational
  metadata, progress, and results.
- **Source Document**: An external text or document selected for parsing,
  chunking, extraction, and provenance tracking, with the first `003` slice
  focused on laws and related formal sources.
- **Candidate Knowledge Item**: A structured claim, entity, relationship,
  requirement, procedure, or similar output derived from source text that
  remains reviewable until promoted.
- **Extraction Policy**: The versioned rules, prompts, and runtime-selection
  choices that define how one bulk run should interpret and transform source
  text.
- **Run Backend Record**: The recorded metadata that identifies which LLM and
  embedding backends and model identifiers were actually used for a run.

## Assumptions & Open Questions *(mandatory)*

### Assumptions

- **A-001**: The bulk enrichment stage extends the reviewable knowledge model
  from `001` rather than replacing it with direct auto-promotion.
- **A-002**: External source texts remain the authoritative substrate for
  enriched knowledge, while LLM outputs remain candidate interpretations.
- **A-003**: Hosted Jina and validated local Jina embedding runtimes can be
  treated as operational alternatives when they stay compatible with the active
  embedding profile.
- **A-004**: Paid LLM runtimes and operator-managed LLM runtimes may produce
  different outputs, and this variability is acceptable if grounding and review
  requirements are satisfied.
- **A-005**: The first implementation slice can focus on operator-driven bulk
  workflows rather than a fully autonomous scheduled pipeline.
- **A-006**: The first source families for `003` should be laws and closely
  related formal or explanatory sources, not chat logs or group discussions.
- **A-006a**: For the first slice, the allowed related source family alongside
  laws is official guidance pages only.
- **A-007**: The repository already contains small evaluation fixtures for MVP
  and embedding checks, but those may be insufficient for validating the first
  legal-first bulk-enrichment slice.
- **A-008**: The minimum acceptable candidate schema for the first slice is
  entities plus claims only.
- **A-009**: The first legal-first corpus should stay Germany-focused but cover
  foreigner-support topics across multiple residence and benefit statuses rather
  than refugee-support topics only.
- **A-010**: The preferred baseline comparison is the same answer path with the
  new `003` enrichment outputs disabled, provided that a comparable baseline is
  available for the selected corpus and validation question set.
- **A-011**: The first validation question set should be project-local and
  manually curated rather than depending on a public benchmark.

### Open Questions

- None for the first clarification pass.

## Scope Boundary *(mandatory)*

- `003` includes source-grounded bulk extraction, reviewable knowledge
  candidate creation, run metadata capture, resumable batch execution, and
  runtime-path traceability.
- `003` includes support for both managed paid and operator-managed runtime
  paths as operational options for the same enrichment workflow.
- `003` starts with legal and related formal source corpora rather than chat or
  group-derived corpora.
- `003` limits the first slice to laws plus official guidance pages as the only
  related source family beyond the laws themselves.
- `003` uses entities plus claims as the minimum acceptable candidate schema for
  the first slice.
- `003` keeps the first slice Germany-focused while broadening the user-domain
  scope to foreigners across multiple statuses rather than refugee-only cases.
- `003` prefers baseline comparison against the same system with the new
  enrichment outputs disabled, when such a comparison is available for the
  selected slice corpus and question set.
- `003` uses a project-local manually curated validation question set for the
  first slice.
- `003` includes one bounded vertical validation slice that reaches answer-level
  evaluation rather than stopping at extraction or ingestion outputs.
- `003` does not require identical LLM outputs across runtime paths.
- `003` does not redefine the embedding contract already established in `002`.
- `003` does not remove reviewer control over trusted knowledge promotion.
- `003` does not make community-chat extraction the primary ingestion target of
  the first slice.
- `003` does not require a fully automated always-on production scheduler in the
  first slice.

## Evidence & References *(mandatory for research-backed or time-sensitive work)*

- **Source**: [specs/001-graph-chatbot-mvp/spec.md](/home/admin2/chat_bot/specs/001-graph-chatbot-mvp/spec.md)
  **Relevance**: Defines grounded answers, provenance, and reviewable knowledge
  states as core product requirements.
  **Date/Freshness**: 2026-03-21
  **Notes**: Supports the truth-boundary and review requirements for enriched
  knowledge.

- **Source**: [specs/002-embedding-runtime-integration/spec.md](/home/admin2/chat_bot/specs/002-embedding-runtime-integration/spec.md)
  **Relevance**: Defines embedding routing, profile-aware graph writes, and
  operational bulk-work concepts already introduced in `002`.
  **Date/Freshness**: 2026-03-25
  **Notes**: Serves as the immediate predecessor stage for enrichment-related
  batch workflows.

- **Source**: [jina_embeddings_playbook.md](/home/admin2/chat_bot/jina_embeddings_playbook.md)
  **Relevance**: Establishes the validated embedding contract and the practical
  equivalence rules for hosted and local Jina runtimes.
  **Date/Freshness**: 2026-04-01
  **Notes**: Supports the distinction between embedding equivalence and LLM
  variability.

- **Source**: [operations_checklist.md](/home/admin2/chat_bot/operations_checklist.md)
  **Relevance**: Defines current operational expectations around embeddings,
  tooling, and model semantics.
  **Date/Freshness**: 2026-04-01
  **Notes**: Supports the run-metadata and truth-boundary assumptions.

- **Source**: [tests/fixtures/evaluation_cases.json](/home/admin2/chat_bot/tests/fixtures/evaluation_cases.json)
  **Relevance**: Shows that the repository already uses bounded evaluation
  question sets, while also indicating that the current set is small and
  oriented to MVP answer behavior rather than the new legal-first enrichment
  slice.
  **Date/Freshness**: 2026-03-21
  **Notes**: Supports the decision to require a slice-specific validation set if
  no suitable public set exists.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Operators can run one bounded source corpus through the bulk
  enrichment workflow and obtain structured candidate outputs with source
  linkage for at least 95% of successfully processed items.
- **SC-002**: A completed bulk run exposes enough metadata for an operator or
  reviewer to identify the effective runtime path, LLM backend, embedding
  backend, and extraction-policy version used for that run.
- **SC-003**: Interrupted bulk runs can resume or restart without requiring full
  reprocessing of already completed items in the same run scope.
- **SC-004**: Reviewers can distinguish approved, rejected, and pending
  knowledge candidates produced by bulk enrichment before those items affect
  trusted answer generation.
- **SC-005**: The first bulk enrichment slice can be executed through both a
  managed paid path and an operator-managed path while preserving one reviewable
  output schema and provenance model.
- **SC-006**: The first bulk enrichment slice operates on laws and related
  formal sources without requiring chat or group corpora as primary input.
- **SC-007**: The first slice produces a fixed validation question set, either
  reused from a suitable existing/public source or generated project-locally,
  and uses it to compare enriched answer behavior against a baseline.
- **SC-008**: The first slice yields a clear go/no-go outcome on whether the
  enrichment approach improves grounded answer behavior enough to justify deeper
  expansion into additional source classes.

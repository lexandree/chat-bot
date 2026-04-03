# Feature Specification: LLM-backed legal extraction

**Feature Branch**: `004-llm-legal-extraction`  
**Created**: 2026-04-03  
**Status**: Draft  
**Input**: User description: "Replace the current scaffold extraction with real LLM-backed legal extraction on top of the completed 003 pipeline, keeping operator-managed Colab/Kaggle runtime as the primary early path and preserving source-grounded reviewable outputs"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Extract grounded legal candidates with a real LLM (Priority: P1)

An operator runs the legal enrichment workflow on a bounded corpus and receives
reviewable legal entities and claims produced by a real LLM rather than a
deterministic placeholder extractor.

**Why this priority**: This is the main value of `004`. Without a real LLM
extractor, the system cannot test whether the enrichment concept works beyond
pipeline wiring.

**Independent Test**: Can be fully tested by running the selected legal corpus
 through the new extractor and verifying that grounded candidate entities and
 claims are created with supporting source fragments, prompt metadata, and no
 automatic trust promotion.

**Acceptance Scenarios**:

1. **Given** a prepared legal corpus, **When** the operator runs the LLM-backed
   extraction workflow, **Then** the system produces reviewable candidate
   entities and claims grounded in cited source fragments.
2. **Given** the LLM returns an output that is structurally invalid or weakly
   grounded, **When** the system processes that response, **Then** the output is
   rejected, isolated, or flagged instead of silently entering trusted support.
3. **Given** the extraction run completes, **When** a reviewer inspects a
   candidate, **Then** they can see the cited source text and the run metadata
   that produced it.

---

### User Story 2 - Run the same extractor across operator-managed and managed contours (Priority: P2)

An operator can run the same legal extraction contract through either an
operator-managed remote GPU contour or a managed paid contour while preserving
the same output schema and provenance model.

**Why this priority**: The project needs a cheap iterative path for development
and a higher-reliability path for later scaling, but both must remain
comparable and auditable.

**Independent Test**: Can be tested by running the same bounded corpus through
both allowed contours and verifying that outputs share one schema, one
provenance model, and contour-specific metadata.

**Acceptance Scenarios**:

1. **Given** an operator selects the operator-managed contour, **When** the run
   starts, **Then** the system records that contour together with the effective
   LLM and embedding backends.
2. **Given** the same corpus is later processed through the managed contour,
   **When** the run completes, **Then** the output remains comparable at the
   schema and provenance level.
3. **Given** an operator-managed run depends on a remote notebook runtime,
   **When** the LLM runtime is interrupted, **Then** the workflow can resume or
   restart without losing auditability of completed work.

---

### User Story 3 - Capture legal references and cross-links that matter for answers (Priority: P3)

A reviewer or evaluator can inspect whether the extractor preserved meaningful
legal cross-references instead of flattening the corpus into isolated claims.

**Why this priority**: The main reason to run extraction on full laws rather
than tiny fragments is to preserve legal structure, internal references, and
supporting context that affects answer quality.

**Independent Test**: Can be tested by selecting questions that depend on
cross-references inside the legal corpus and verifying that the resulting
candidates still point back to the relevant source sections.

**Acceptance Scenarios**:

1. **Given** a legal section refers to another section or requirement,
   **When** the extractor processes that section, **Then** the resulting
   candidates preserve the supporting source references needed for reviewer
   inspection.
2. **Given** the same topic appears across multiple legal sections, **When**
   the run completes, **Then** the system does not lose the distinction between
   separate grounded claims and their originating sections.

### Edge Cases

- What happens when the LLM emits plausible claims without sufficiently precise
  source grounding?
- What happens when one legal section yields multiple overlapping candidate
  claims?
- What happens when operator-managed and managed contours produce materially
  different candidates for the same source section?
- What happens when the notebook runtime is interrupted in the middle of a
  batch and only part of the corpus has completed extraction?
- What happens when a legal cross-reference is cited indirectly or only
  partially in the model output?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST support real LLM-backed extraction for the legal
  enrichment workflow introduced in `003`.
- **FR-002**: The LLM-backed extractor MUST produce reviewable candidate
  entities and claims that remain grounded in specific source fragments.
- **FR-003**: The system MUST reject, isolate, or flag extraction outputs that
  are structurally invalid or inadequately grounded.
- **FR-004**: The system MUST record the effective runtime contour, LLM
  backend, embedding backend, model identifier, and extraction-policy or prompt
  version for each extraction run.
- **FR-005**: The system MUST support the same extraction contract across an
  operator-managed contour and a managed contour.
- **FR-006**: The operator-managed contour MUST support remote notebook-style
  execution without changing the source-grounding or review contract.
- **FR-007**: The extraction workflow MUST remain resumable or restart-safe for
  interrupted runs.
- **FR-008**: The system MUST preserve enough source linkage to inspect legal
  cross-references and section-to-section support during review.
- **FR-009**: The system MUST keep all new LLM-derived candidates out of trusted
  answer support until explicit review-state promotion.
- **FR-010**: The system MUST preserve the `003` embedding contract and local
  graph-write embedding rule while introducing the new LLM extractor.

### Key Entities *(include if feature involves data)*

- **LLM Extraction Run**: A tracked execution of the legal extractor over a
  bounded source corpus with contour, model, prompt, and progress metadata.
- **Extraction Prompt Contract**: The versioned instruction set and structured
  output format that defines what the extractor may emit.
- **Grounded Candidate Claim**: A reviewable claim produced by the LLM and tied
  to one or more supporting source fragments.
- **Cross-reference Support Record**: The source-linked evidence that shows how
  a legal claim depends on one or more related sections.

## Assumptions & Open Questions *(mandatory)*

### Assumptions

- **A-001**: `003` remains the base operational scaffold for legal source
  loading, embeddings, review gating, and baseline-versus-enriched validation.
- **A-002**: The primary early development contour for `004` is
  operator-managed remote GPU execution through Colab-style or Kaggle-style
  notebooks.
- **A-003**: The local Jina-compatible embedding path validated in `003`
  remains the graph-write embedding path for `004`.
- **A-004**: The first `004` slice should stay bounded to the current legal
  corpus rather than expanding the source families immediately.
- **A-005**: The system does not need identical outputs across LLM contours;
  it needs grounded, reviewable, policy-compliant outputs.

### Open Questions

- **Q-001**: What is the smallest structured output contract that preserves
  enough legal structure for useful review without overcomplicating the first
  `004` slice?
- **Q-002**: Which cross-reference patterns should be treated as mandatory in
  the first `004` validation set?

## Evidence & References *(mandatory for research-backed or time-sensitive work)*

- **Source**: `/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/spec.md`
  **Relevance**: Defines the completed scaffold, review boundary, runtime
  contours, and legal-first corpus assumptions that `004` extends
  **Date/Freshness**: 2026-04-03
  **Notes**: `004` is an extension of the completed `003` operational slice.

- **Source**: `/home/admin2/chat_bot/jina_embeddings_playbook.md`
  **Relevance**: Defines the validated embedding contract and home-GPU runtime
  path that `004` should preserve
  **Date/Freshness**: 2026-04-03
  **Notes**: `004` changes the extraction layer, not the embedding contract.

- **Source**: `/home/admin2/chat_bot/data/legal_xml/`
  **Relevance**: Holds the bounded legal corpus used for current local import
  and verification
  **Date/Freshness**: 2026-04-03
  **Notes**: The actual XML files are local operator data and are not committed.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A bounded legal corpus can be processed through a real LLM-backed
  extractor without breaking the `003` review and provenance model.
- **SC-002**: Every candidate emitted by the first `004` slice includes enough
  source linkage for a reviewer to inspect its grounding.
- **SC-003**: The same extraction contract can be executed through the
  operator-managed contour and the managed contour with run metadata that makes
  the differences explicit.
- **SC-004**: The first `004` validation slice demonstrates whether the real
  extractor improves the usefulness of enriched legal support over the
  non-LLM `003` baseline.

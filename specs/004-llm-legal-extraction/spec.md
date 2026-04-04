# Feature Specification: LLM-backed legal extraction

**Feature Branch**: `004-llm-legal-extraction`  
**Created**: 2026-04-03  
**Status**: Draft  
**Input**: User description: "Build stage 004 around a structural legal graph baseline plus LLM-backed proposition extraction, with operator-managed notebook runtimes as the primary early path and reviewable source-grounded outputs"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Build a structural legal baseline that can resolve and traverse explicit legal references (Priority: P1)

A user or operator can resolve explicit legal references and navigate the
minimum legal graph structure before any advanced semantic enrichment is added.

**Why this priority**: A legal system without explicit citation resolution,
typed legal links, and structural hierarchy is not a valid baseline. `004`
must first establish a legal graph baseline that is stronger than the `003`
scaffold.

**Independent Test**: Can be fully tested by loading a bounded legal corpus and
verifying that exact references such as `§ 4 AufenthG` resolve to the correct node,
that explicit legal citations become typed graph edges, and that shallow graph
traversal returns the expected directly connected legal context.

**Acceptance Scenarios**:

1. **Given** a loaded legal corpus, **When** a user asks for an exact legal
   reference such as `§ 4 AufenthG`, **Then** the system resolves the matching
   legal unit without requiring semantic inference.
2. **Given** a legal section cites or amends another section, **When** the
   structural graph is built, **Then** the system stores that explicit relation
   as a typed legal edge rather than collapsing it into generic similarity.
3. **Given** a resolved legal node, **When** a shallow graph traversal is run,
   **Then** the system returns a bounded set of directly connected legal nodes
   under a typed traversal policy.

---

### User Story 2 - Extract grounded legal propositions with a real LLM on top of the structural baseline (Priority: P2)

An operator runs the legal enrichment workflow on a bounded corpus and receives
reviewable legal proposition candidates produced by a real LLM on top of the
structural legal graph baseline.

**Why this priority**: This is the core semantic extension of `004`, but it is
only meaningful after explicit legal structure, citation resolution, and
baseline traversal already exist.

**Independent Test**: Can be fully tested by running the selected legal corpus
through the new extractor and verifying that grounded proposition candidates
are created with supporting source fragments, prompt metadata, and no automatic
trust promotion.

**Acceptance Scenarios**:

1. **Given** a prepared legal corpus, **When** the operator runs the LLM-backed
   extraction workflow, **Then** the system produces reviewable proposition
   candidates grounded in cited source fragments and structural legal context.
2. **Given** the LLM returns an output that is structurally invalid or weakly
   grounded, **When** the system processes that response, **Then** the output is
   rejected, isolated, or flagged instead of silently entering trusted support.
3. **Given** the extraction run completes, **When** a reviewer inspects a
   candidate, **Then** they can see the cited source text, the structural legal
   parents, and the run metadata that produced it.

---

### User Story 3 - Run the same extraction contract across operator-managed and managed contours (Priority: P3)

An operator can run the same legal extraction contract through either an
operator-managed remote GPU contour or a managed paid contour while preserving
the same output schema and provenance model.

**Why this priority**: The project needs a cheap iterative path for development
and a higher-reliability path for later scaling, but both must remain
comparable and auditable.

**Independent Test**: Can be tested by running the full bounded corpus through
the operator-managed contour, then verifying on a bounded managed-contour smoke
run that outputs share one schema, one provenance model, and contour-specific
metadata without requiring a full paid-corpus pass.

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
4. **Given** paid managed APIs have scarce token budgets, **When** the first
   `004` slice is accepted, **Then** acceptance does not require a full-corpus
   managed run.

### Edge Cases

- What happens when an exact legal reference resolves to multiple versions or
  validity windows of the same norm?
- What happens when explicit legal structure and semantic extraction disagree
  about what another section means?
- What happens when the LLM emits plausible claims without sufficiently precise
  source grounding?
- What happens when one legal section yields multiple overlapping proposition
  candidates?
- What happens when operator-managed and managed contours produce materially
  different candidates for the same source section?
- What happens when the notebook runtime is interrupted in the middle of a
  batch and only part of the corpus has completed extraction?
- What happens when a legal cross-reference is cited indirectly or only
  partially in the model output?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST build a structural legal graph baseline with
  explicit legal hierarchy and exact reference resolution before relying on
  LLM-derived semantics.
- **FR-002**: The structural baseline MUST parse and store explicit legal
  cross-references as typed legal edges rather than generic similarity links.
- **FR-002a**: The mandatory typed legal relations for the first structural
  baseline are `CITES`, `DEFINES`, `EXCEPTION_TO`, `AMENDS`, and
  `SUPERSEDED_BY`.
- **FR-003**: The system MUST support a bounded online traversal policy with
  explicit depth, edge-type, and fanout limits for structural legal expansion.
- **FR-004**: The system MUST support real LLM-backed proposition extraction on
  top of the structural legal graph baseline.
- **FR-005**: The LLM-backed extractor MUST produce reviewable proposition
  candidates that remain grounded in specific source fragments and structural
  legal parents.
- **FR-005a**: The minimum structured output contract for the first `004` slice
  is proposition text, proposition type, supporting source citations, and
  structural parent references.
- **FR-006**: The system MUST reject, isolate, or flag extraction outputs that
  are structurally invalid or inadequately grounded.
- **FR-006a**: Structurally invalid extraction outputs MUST be rejected;
  structurally valid but weakly grounded outputs MUST be flagged; ambiguous,
  overlapping, or duplicate candidates MAY be isolated while remaining
  auditable in run records.
- **FR-007**: The system MUST record the effective runtime contour, LLM
  backend, embedding backend, model identifier, and extraction-policy or prompt
  version for each extraction run.
- **FR-008**: The system MUST support the same extraction contract across an
  operator-managed contour and a managed contour.
- **FR-008a**: The first `004` acceptance path MUST be executable through the
  operator-managed notebook contour without requiring full-corpus managed paid
  inference.
- **FR-009**: The operator-managed contour MUST support remote notebook-style
  execution without changing the source-grounding or review contract.
- **FR-009a**: The managed contour MUST remain contract-compatible, but the
  first `004` slice MAY validate it through bounded smoke or fixture runs
  instead of a full paid-corpus pass.
- **FR-009b**: The first managed-contour smoke validation MUST use the fixed
  `004` validation fixture or an explicitly bounded subset derived from it
  rather than a full-corpus paid run.
- **FR-010**: The extraction workflow MUST remain resumable or restart-safe for
  interrupted runs.
- **FR-011**: The system MUST keep all new LLM-derived candidates out of
  trusted answer support until explicit review-state promotion.
- **FR-012**: The system MUST preserve the `003` embedding contract and local
  graph-write embedding rule while introducing the new LLM extractor.
- **FR-013**: The legal graph baseline and extracted candidates MUST support
  temporal validity fields sufficient to prevent obviously stale norms from
  being treated as current by default.
- **FR-013a**: The first `004` slice MUST resolve to the current version of a
  legal norm by default, and MUST support `as-of` resolution when a relevant
  date is provided by the user or evaluation case.
- **FR-014**: The first `004` slice MUST include a legal evaluation harness
  that measures retrieval and proposition-quality behavior against a fixed
  validation set.
- **FR-014a**: The first `004` validation set MUST cover at least direct
  section cites, amendment or version links, and exception or condition
  references.
- **FR-015**: The first `004` slice MUST NOT depend on learning-to-rank,
  cross-encoder reranking, hypothetical question nodes, or heavy online GDS
  traversal in order to be considered complete.

### Key Entities *(include if feature involves data)*

- **Structural Legal Node**: A version-aware legal unit such as law, article,
  paragraph, fragment, or proposition parent, with explicit place in the legal
  hierarchy.
- **Typed Legal Edge**: An explicit relation such as `CITES`, `AMENDS`,
  `DEFINES`, `EXCEPTION_TO`, `REQUIRES`, or `APPLIES_IF`.
- **LLM Extraction Run**: A tracked execution of the legal extractor over a
  bounded source corpus with contour, model, prompt, and progress metadata.
- **Extraction Prompt Contract**: The versioned instruction set and structured
  output format that defines what the extractor may emit.
- **Grounded Proposition Candidate**: A reviewable proposition produced by the
  LLM and tied to one or more supporting source fragments and structural legal
  parents.
- **Traversal Policy**: The bounded online graph expansion policy that defines
  which edge types, depths, and fanout limits are allowed during retrieval.

## Clarifications

### Session 2026-04-04

- Q: Which typed legal relations are mandatory in the first structural baseline? → A: `CITES + DEFINES + EXCEPTION_TO + AMENDS/SUPERSEDED_BY`
- Q: What exact online traversal policy should be treated as canonical for exact-reference lookup, structural expansion, and explanation paths? → A: Resolve all explicit references; default depth `1`; allow depth `2` only for `DEFINES`, `APPLIES_IF`, and `REQUIRES`; keep `EXCEPTION_TO` and `EXCLUDES_IF` high-priority but non-recursive beyond depth `1`; use `AMENDS` and `SUPERSEDED_BY` mainly for temporal/status logic; do not use `SEMANTICALLY_RELATED` for deep online traversal in the first `004` slice.
- Q: Which cross-reference patterns should be treated as mandatory in the first `004` validation set? → A: `direct section cites + amendment/version links + exception/condition references`
- Q: What is the smallest structured output contract that preserves enough legal structure for useful review without overcomplicating the first `004` slice? → A: `text + type + citations + structural parent refs`
- Q: What should the default temporal behavior be for legal norm resolution in the first `004` slice? → A: `current version unless an as-of date is provided`

## Assumptions & Open Questions *(mandatory)*

### Assumptions

- **A-001**: `003` remains the base operational scaffold for legal source
  loading, embeddings, review gating, and baseline-versus-enriched validation.
- **A-002**: The primary early development contour for `004` is
  operator-managed remote GPU execution through Colab-style or Kaggle-style
  notebooks.
- **A-002a**: Managed paid APIs remain a secondary contour for compatibility and
  later production-facing operation, but the first measured `004` slice should
  avoid spending scarce paid-token budget on full-corpus experimentation.
- **A-003**: The local Jina-compatible embedding path validated in `003`
  remains the graph-write embedding path for `004`.
- **A-004**: The first `004` slice should stay bounded to the current legal
  corpus rather than expanding the source families immediately.
- **A-004a**: First-slice acceptance examples should use references present in
  the currently loaded bounded corpus; `StAG` remains a later expansion target
  unless the corpus is extended accordingly.
- **A-005**: The system does not need identical outputs across LLM contours;
  it needs grounded, reviewable, policy-compliant outputs.
- **A-006**: The baseline for `004` is not the raw `003` scaffold alone but a
  stronger structural legal graph baseline with exact reference resolution and
  typed legal edges.

### Open Questions

## Evidence & References *(mandatory for research-backed or time-sensitive work)*

- **Source**: `/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/spec.md`
  **Relevance**: Defines the completed scaffold, review boundary, runtime
  contours, and legal-first corpus assumptions that `004` extends
  **Date/Freshness**: 2026-04-03
  **Notes**: `004` is an extension of the completed `003` operational slice.

- **Source**: `/home/admin2/chat_bot/external_research2_meta.md`
  **Relevance**: Captures the consensus critique of the proposed legal
  extraction architecture and identifies what belongs in the first `004` slice
  versus later optimization
  **Date/Freshness**: 2026-04-04
  **Notes**: Used to sharpen the `004` scope into structural baseline plus LLM
  semantic enrichment.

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

- **SC-001**: A bounded legal corpus can be loaded into a structural legal
  baseline that resolves exact references and stores typed explicit legal links.
- **SC-002**: A bounded legal corpus can be processed through a real LLM-backed
  proposition extractor without breaking the `003` review and provenance model.
- **SC-003**: Every proposition candidate emitted by the first `004` slice
  includes enough source linkage and structural parent context for a reviewer
  to inspect its grounding.
- **SC-004**: The same extraction contract can be executed through the
  operator-managed contour and the managed contour with run metadata that makes
  the differences explicit.
- **SC-005**: The first `004` validation slice demonstrates whether LLM-backed
  proposition extraction improves usefulness over the structural legal baseline
  rather than over the raw `003` scaffold alone.

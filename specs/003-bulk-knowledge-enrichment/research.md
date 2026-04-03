# Research: Bulk knowledge enrichment

## Decision 1: Start `003` with laws plus official guidance pages only

**Decision**: The first `003` slice should process a bounded corpus of laws and
closely related official guidance pages, while explicitly deferring court
explanations and community-derived material.

**Rationale**: Laws provide the cleanest truth substrate and official guidance
adds practical procedural context without collapsing the trust model. This gives
the first slice enough semantic variety to test the enrichment concept while
keeping provenance and review states manageable.

**Alternatives considered**:
- Laws only: simpler, but too narrow to test whether enrichment helps with
  practical answerability.
- Add court explanations immediately: valuable, but introduces a harder layer of
  applicability and interpretive conflict too early.
- Add community notes or chat data immediately: useful later, but introduces a
  different trust class before the legal-first workflow is proven.

## Decision 1a: Keep the first corpus Germany-focused but broader than refugee-only scope

**Decision**: The first corpus should stay Germany-focused while covering
foreigner-support topics across multiple residence and benefit statuses rather
than refugee-only topics.

**Rationale**: This stays aligned with the existing product direction while
avoiding an artificially narrow first slice that would under-test the value of
the enrichment approach.

**Alternatives considered**:
- Refugee-only scope: simpler, but too narrow for the intended user domain.
- General all-law Germany corpus: too broad for the first vertical slice.

## Decision 2: Treat the first slice as a vertical validation, not an extraction-only pipeline

**Decision**: The first implementation must run as a bounded end-to-end slice
from source corpus through reviewable graph candidates to answer-level
evaluation against a fixed question set.

**Rationale**: The main product risk is not whether the system can produce
plausible structure, but whether that structure improves grounded answers enough
to justify deeper investment. A vertical validation slice produces an explicit
go/no-go signal.

**Alternatives considered**:
- Build extraction and storage first, evaluate later: easier to stage, but risks
  months of work on a pipeline that does not improve the answer path.
- Build only evaluation against existing graph content: useful for baseline, but
  does not validate the enrichment concept itself.

## Decision 3: Use a minimal candidate schema of entities plus claims, with source anchors

**Decision**: The first slice should model a minimal candidate schema centered on
source documents, extracted entities, and extracted claims, with explicit
grounding back to source fragments. Procedures and requirements may still be
represented, but only through the claim layer in the first slice.

**Rationale**: Entities plus claims are the smallest reusable structure that can
support provenance, review, and answer-path comparison without overdesigning a
legal ontology before the concept is validated.

**Alternatives considered**:
- Broader first schema with procedures, requirements, authorities, exceptions,
  and temporal qualifiers all as first-class extracted outputs: more expressive,
  but too much complexity for the proof stage.
- Claims only with no extracted entities: smaller, but weak for linking and
  graph expansion.

## Decision 4: Keep one review boundary across both runtime contours

**Decision**: Both the managed paid contour and the operator-managed contour
must produce the same candidate schema, provenance model, and review state
rules.

**Rationale**: The purpose of multiple runtime contours is operational
flexibility, not semantic drift. If different contours require different review
or trust semantics, the evaluation result becomes impossible to interpret.

**Alternatives considered**:
- Looser review for the paid contour: operationally tempting, but violates the
  constitution and creates an unsafe trust model.
- Separate schemas per contour: easier for experimentation, but destroys
  comparability.

## Decision 5: Record both runtime contour and effective backend details per run

**Decision**: Every bulk enrichment run should record the selected runtime
contour plus the effective LLM backend, effective embedding backend, model
identifier, and extraction-policy version.

**Rationale**: The project explicitly allows variability in LLM outputs while
requiring stable provenance and auditability. Without per-run runtime metadata,
review and evaluation results cannot be compared meaningfully.

**Alternatives considered**:
- Record only a human-readable run name: too weak for auditability.
- Record only the contour and not the actual backends: insufficient when
  failover or operator substitution occurs.

## Decision 6: The operator-managed contour should assume Colab-style or Kaggle-style LLM plus home-GPU embeddings

**Decision**: For planning purposes, the operator-managed contour should assume
an open-weights LLM running in a remote Colab-style or Kaggle-style GPU
environment and embeddings generated through the home-GPU Jina `llama-server`
path already used in this repository.

**Rationale**: This matches the discussed low-cost batch-processing strategy for
iterative pipeline debugging without contaminating the higher-level feature spec
with tool-specific details. It also aligns with the existing repository
guidance that embeddings are already validated locally on separate hardware.

**Alternatives considered**:
- Keep the operator-managed contour abstract in planning: cleaner, but too vague
  for operator quickstart and contract design.
- Put both LLM and embeddings in the same remote runtime: possible later, but
  not aligned with the known repository setup.

## Decision 7: Reuse existing evaluation fixtures only as precedent, not as the slice benchmark

**Decision**: Treat the existing MVP and embedding evaluation fixtures as
precedent for bounded testing, but use a new project-local manually curated
legal-first validation set for the first `003` slice.

**Rationale**: The current fixtures are too small and too generic to validate
the answer impact of the new legal-first enrichment path. The project still
benefits from following the same bounded-fixture discipline.

**Alternatives considered**:
- Reuse `tests/fixtures/evaluation_cases.json` as-is: faster, but too weak and
  not tightly tied to the selected corpus.
- Depend on finding a public benchmark first: desirable in theory, but not
  necessary for the first slice.

## Decision 8: Baseline comparison should disable only the new enrichment outputs, not the rest of the system

**Decision**: The validation baseline should compare the normal answer path
without the newly added `003` enrichment outputs against the same answer path
with those outputs enabled, where a comparable baseline is available for the
selected corpus and question set.

**Rationale**: This isolates the incremental value of `003` rather than
retesting the entire chatbot stack from scratch.

**Alternatives considered**:
- Compare against an empty or pre-001 system: too coarse and not informative for
  the current stage.
- Compare only enrichment quality without answer generation: misses the product
  question.

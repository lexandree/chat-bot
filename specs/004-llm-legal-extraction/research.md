# Research: LLM-backed legal extraction

## Decision 1: Treat the structural legal graph as the real `004` baseline

**Decision**: The baseline for `004` is not the raw `003` scaffold. It is a
structural legal graph baseline with exact reference resolution, legal
hierarchy, typed legal edges, temporal defaults, and bounded traversal.

**Rationale**: A legal system must already resolve explicit citations such as
`§ 6 StAG` before semantic enrichment is measured. Comparing LLM extraction
against a weaker, non-structural baseline would hide whether the semantic layer
really adds value.

**Alternatives considered**:
- Compare against raw `003`: rejected because `003` is a scaffold and not a
  proper legal graph baseline.
- Build only LLM extraction first: rejected because there would be no strong
  structural comparison point.

## Decision 2: The first structural baseline must type only a minimum legal edge set

**Decision**: The mandatory typed legal relations for the first `004` slice are:

- `CITES`
- `DEFINES`
- `EXCEPTION_TO`
- `AMENDS`
- `SUPERSEDED_BY`

**Rationale**: This set is the smallest useful legal baseline that supports:

- explicit citation resolution
- definitional support
- exception handling
- temporal or version-aware legal status

It is enough to make the graph legally meaningful without requiring a full legal
ontology in the first slice.

**Alternatives considered**:
- `CITES` only: rejected because it is too weak for legal meaning.
- Full relation set from day one: rejected as too broad for the first slice.

## Decision 3: Keep online traversal shallow and typed

**Decision**: The canonical online traversal policy is:

- resolve all explicit references and store them as typed edges
- default online traversal depth `1`
- allow depth `2` only for:
  - `DEFINES`
  - `APPLIES_IF`
  - `REQUIRES`
- keep `EXCEPTION_TO` and `EXCLUDES_IF` as high-priority direct signals, but do
  not recurse through them beyond depth `1`
- use `AMENDS` and `SUPERSEDED_BY` mainly for temporal and legal-status logic
- do not use `SEMANTICALLY_RELATED` for deep online traversal in the first
  `004` slice

**Rationale**: Legal graphs are easy to over-expand. Unlimited online traversal
would create noise, centrality bias, and unstable explanations. The first slice
must prefer bounded, interpretable expansion.

**Alternatives considered**:
- Unbounded recursive traversal: rejected as noisy and operationally unsafe.
- Depth `0` only: rejected because it loses too much directly relevant legal
  context.

## Decision 4: Use a minimum proposition output contract, not a full legal frame

**Decision**: The minimum LLM proposition output contract is:

- proposition text
- proposition type
- supporting source citations
- structural parent references

**Rationale**: This is enough for reviewability, grounding, and downstream
retrieval experiments without prematurely forcing a full structured legal frame
with subject/object normalization and many optional fields.

**Alternatives considered**:
- Proposition text only: rejected as too weak for review and grounding.
- Full legal frame from day one: rejected because it would slow down the first
  slice with ontology complexity.

## Decision 5: Default to current-version resolution, with `as-of` support

**Decision**: Resolve to the current version of a legal norm by default, and
support `as-of` resolution when a relevant date is provided by the user or the
evaluation case.

**Rationale**: Legal search must avoid silently preferring stale norms. At the
same time, requiring a date on every query would make the first slice awkward
for normal use.

**Alternatives considered**:
- Current version only, no temporal override: rejected as too weak for legal
  correctness.
- Always require explicit `as-of` date: rejected as too heavy for the first
  slice.
- Return all versions by default: rejected as too noisy.

## Decision 6: The first validation set should test structural legal competence

**Decision**: The mandatory cross-reference patterns in the first `004`
validation set are:

- direct section cites
- amendment or version links
- exception or condition references

**Rationale**: These are the legal reference patterns that most clearly prove
whether the graph baseline is doing meaningful legal work before semantic
enrichment is considered.

**Alternatives considered**:
- Direct cites only: rejected as too narrow.
- Broad coverage of all possible legal patterns from day one: rejected as too
  wide for the first slice.

## Decision 7: Keep notebook-first execution as the primary operator contour

**Decision**: The primary early runtime contour for `004` remains
operator-managed notebook execution through Colab-style or Kaggle-style
sessions, while preserving the local Jina-compatible graph-write embedding path.
Managed paid APIs remain a secondary contour and should first be exercised with
small smoke or fixture runs rather than mandatory full-corpus evaluation.

**Rationale**: This is already operationally proven in `003`, lowers iteration
cost, and keeps the semantic extraction work on the path where the team will
actually use it first. It also avoids treating scarce paid-token budgets as a
precondition for first-slice progress.

**Alternatives considered**:
- Managed paid runtime first: simpler in some respects, but less aligned with
  the current iteration workflow and unnecessarily expensive for early
  experimentation.
- Fully local LLM runtime first: rejected because the current strongest GPU
  path is notebook-oriented.

## Decision 8: Carry notebook and managed contours in parallel, but not at equal evaluation depth

**Decision**: `004` should preserve a managed-API contour in the design and
contracts from day one, but the first measured slice should require only:

- full-corpus evaluation on the operator-managed notebook contour
- bounded smoke or fixture validation on the managed contour

**Rationale**: This keeps the system honest about future production-facing API
use without making expensive external inference the gating factor for day-to-day
development and debugging.

**Alternatives considered**:
- Ignore managed APIs entirely until much later: rejected because it would
  increase future integration risk.
- Require equal full-corpus evaluation on both contours from day one: rejected
  because it would waste scarce paid-token budget before the extraction contract
  and notebook workflow stabilize.

## Decision 9: Defer ranking and GDS-heavy optimizations until after the first measured baseline

**Decision**: The following remain explicitly out of the first completion slice:

- learning-to-rank
- cross-encoder reranking
- hypothetical question nodes
- heavy online GDS traversal

**Rationale**: These may all be useful, but they are optimization layers. The
first `004` slice must first prove:

- that the structural legal baseline works
- that proposition extraction adds value above that baseline

without conflating those gains with later optimization layers.

**Alternatives considered**:
- Add reranking and graph intelligence immediately: rejected because it would
  make it much harder to attribute gains or failures to the right layer.

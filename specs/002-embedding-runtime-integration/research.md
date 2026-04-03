# Research: Embedding runtime integration and safe reindex

## Decision 1: Support exactly two embedding runtime modes for `002`

**Decision**: Support hosted Jina API and local Jina `llama-server` as the only
embedding runtime modes in this feature.

**Rationale**: These are the only modes already validated operationally and
against retrieval behavior. Adding more modes now would increase config and test
complexity without serving the current product stage.

**Alternatives considered**:
- More backend variants from day one: flexible, but unnecessary scope expansion.
- Only one backend: simpler, but does not satisfy the known online vs. nightly
  operating split.

## Decision 2: Preserve one validated retrieval contract across both backends

**Decision**: Keep a single retrieval contract across all embedding modes:
`Query: ` for query text, `Document: ` for indexed text, normalized vectors, and
`1024` dimensions.

**Rationale**: The local comparison artifacts and playbooks already validate this
contract. The project would gain little from per-backend semantic drift and
would risk mixed-index corruption.

**Alternatives considered**:
- Backend-specific prefix or dimensionality behavior: possible, but would force
  more migration logic and profile checks immediately.
- Unnormalized vectors: inconsistent with the validated local/API comparison
  workflow.

## Decision 3: Treat `Q8` as the default local runtime and forbid `XXS`

**Decision**: Use `Q8` as the default local profile, keep `F16` as fallback or
comparison only, and reject `XXS`.

**Rationale**: The local Jina comparison outputs show that `Q8` stays close to
hosted API retrieval while being operationally cheaper than `F16`. `XXS` shows
weaker vector agreement and should not enter the active production path.

**Alternatives considered**:
- `F16` as default local mode: higher cost with no meaningful validated gain so
  far.
- `XXS`: explicitly rejected by the evidence already collected.

## Decision 4: Keep embedding metadata lightweight on content nodes

**Decision**: Store only `embedding_v1`, `embedding_updated_at`, and
`embedding_profile_id` on embedded nodes, with the full contract moved to
`EmbeddingProfile`.

**Rationale**: This preserves the simplified model already agreed for `001`,
keeps migrations manageable, and avoids repeating heavy metadata on every node.

**Alternatives considered**:
- Full metadata pack on every embedded node: more explicit locally, but too
  heavy for the current graph size and workflow maturity.
- No explicit profile id on nodes: simpler, but too weak for reindex safety.

## Decision 5: Use direct driver or Aura `query/v2` for large embedding writes

**Decision**: Treat MCP as optional inspection and small-mutation tooling, but
use a direct Neo4j client or Aura `query/v2` for large vector writes.

**Rationale**: In practice, large vector payloads were unreliable through MCP
alone, while Aura `query/v2` successfully handled real seed embedding writes.

**Alternatives considered**:
- MCP for all writes: convenient, but not reliable enough for `1024`-dimensional
  bulk updates.
- Delaying large writes entirely: blocks real ingestion and reindex work.

## Decision 6: Reindex should be profile-aware and skip already-current content

**Decision**: Reindex logic should compare target profile id against existing
node metadata and skip already-current items unless a force mode is selected.

**Rationale**: The first real risk once multiple embedding modes exist is not
backend availability but accidental recomputation or mixed-profile retrieval
surfaces.

**Alternatives considered**:
- Full rewrite every time: simpler implementation, but operationally wasteful.
- No profile checks: too dangerous for vector consistency.

## Decision 7: First implementation should support dry-run and resumability

**Decision**: The initial reindex workflow must include dry-run and resumable
progress behavior.

**Rationale**: Local nightly bulk mode is already part of the intended operating
model. Without dry-run and resume, the first interruption or profile change would
turn reindex into a brittle manual process.

**Alternatives considered**:
- Implement only one-shot reindex first: smaller short-term build, but poor
  operational value.
- Full scheduler/orchestration system immediately: premature for the current
  project stage.

## Decision 8: User-facing query embeddings should use managed local-first failover

**Decision**: User-facing query embedding requests should prefer the local Jina
`llama-server`, fall back to hosted Jina API when local is unavailable, and
switch new requests back to local once health checks confirm recovery.

**Rationale**: For live traffic the main operational goals are resource savings
and availability. Explicit health-based failover preserves service continuity
without requiring the operator to manually flip backends during outages.

**Alternatives considered**:
- Strict explicit per-request backend selection for user queries: more
  reproducible, but too costly operationally for the stated resource goals.
- Local-only for all interactive traffic: cheaper, but degrades availability.

## Decision 9: Ingestion and graph-write workflows should remain local-only

**Decision**: Ingestion, seed loading, reindex, and graph-write workflows should
use only the local Jina `llama-server` backend in `002`.

**Rationale**: These workflows define the canonical graph embedding surface and
should not drift across providers. Keeping them local-only preserves a stable
write path and avoids silent profile contamination of the graph store.

**Alternatives considered**:
- Allow hosted API fallback for graph writes: more available, but weakens
  reproducibility of stored embeddings.

## Decision 10: Resume state should start in a file-backed operational store

**Decision**: For the first implementation, resume state should live in a local
file-backed operational store that is explicit, inspectable, and kept outside
the canonical domain graph.

**Rationale**: Resume state is operational bookkeeping rather than domain
knowledge. A file-backed store is the smallest working option for `002`, keeps
the graph clean, and avoids prematurely introducing PostgreSQL dependency
expansion into the reindex path.

**Alternatives considered**:
- Store resume state in Neo4j domain nodes: possible, but muddies the graph model.
- PostgreSQL-backed state from day one: viable later, but unnecessary for the
  first operational slice.
- Delay resume entirely: operationally weak.

## Decision 11: Define "fully current" at the selected scope level

**Decision**: A node family is fully current only when every node in the
selected reindex scope is either updated to the target `embedding_profile_id`
with the expected dimension or explicitly excluded by scope/filter rules.

**Rationale**: This prevents partial reindex progress from being reported as a
fully current retrieval surface and gives dry-run plus audit reporting a stable
operational threshold.

**Alternatives considered**:
- Treat a family as current once most nodes are updated: too ambiguous for safe
  retrieval operations.
- Treat any family with mixed states as acceptable: hides migration drift.

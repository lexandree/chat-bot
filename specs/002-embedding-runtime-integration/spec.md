# Feature Specification: Embedding runtime integration and safe reindex

**Feature Branch**: `002-embedding-runtime-integration`  
**Created**: 2026-03-25  
**Status**: Draft  
**Input**: User description: "Embedding backend abstraction, ingestion integration, and safe reindex pipeline for Jina API and local llama-server with profile-aware Neo4j writes"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Route user query embeddings through managed local-first failover (Priority: P1)

The system serves user-facing query embeddings through the local Jina
`llama-server` when it is healthy, automatically falls back to hosted Jina API
when the local runtime is unavailable, and returns new user queries to local
mode after health checks confirm recovery.

**Why this priority**: User-facing request flow must remain available while still
favoring the local runtime to conserve provider resources.

**Independent Test**: Can be fully tested by simulating a healthy local runtime,
forcing local failure, observing API fallback for user queries, then restoring
local health and confirming that new user queries switch back to local mode.

**Acceptance Scenarios**:

1. **Given** the local `llama-server` is healthy, **When** a user query needs an
   embedding, **Then** the system uses the local backend under the active query
   profile.
2. **Given** the local `llama-server` becomes unavailable, **When** a new user
   query arrives, **Then** the system routes it through hosted Jina API and
   records the actual backend used.
3. **Given** the system is temporarily serving user queries through hosted API,
   **When** background health checks confirm that the local runtime has
   recovered, **Then** subsequent user queries switch back to the local backend.

---

### User Story 2 - Keep graph embeddings profile-consistent during reindex (Priority: P2)

A maintainer runs a reindex operation and the system updates only the content
that needs a new embedding profile, while preventing mixed-profile retrieval
states inside one active index path.

**Why this priority**: Once multiple embedding modes exist, the main risk is not
just availability but accidental mixing of incompatible vectors in the same
retrieval surface.

**Independent Test**: Can be tested by marking some graph nodes as already
current under the active profile, running reindex, and confirming that only
outdated nodes are selected and rewritten.

**Acceptance Scenarios**:

1. **Given** a graph node already has the active embedding profile, **When** a
   reindex job runs for that same profile, **Then** the node is skipped unless a
   force option is explicitly requested.
2. **Given** a graph node has no embedding profile or an outdated profile,
   **When** a reindex job runs, **Then** the node is selected for update and
   receives the current profile metadata.
3. **Given** an operator requests a dry run, **When** the reindex job evaluates
   graph content, **Then** it reports what would be updated without changing the
   stored embeddings.

---

### User Story 3 - Resume and audit a long-running local bulk job (Priority: P3)

A maintainer starts a longer local bulk reindex job and can monitor progress,
resume after interruption, and confirm which content was updated under the active
profile.

**Why this priority**: Local bulk embedding exists specifically for larger
nightly or batch updates. Without resume and progress visibility, the workflow is
operationally fragile.

**Independent Test**: Can be tested by starting a reindex job, interrupting it,
restarting it, and verifying that progress resumes without recomputing already
finished work unnecessarily.

**Acceptance Scenarios**:

1. **Given** a bulk reindex job is interrupted after partial progress, **When**
   it is resumed, **Then** already completed items are not recomputed
   unnecessarily and remaining items continue from the saved state.
2. **Given** a bulk reindex job is running, **When** an operator inspects job
   output, **Then** the process reports progress, selected backend, active
   profile, and counts of updated and skipped items.
3. **Given** a backend variant is forbidden for this project, **When** an
   operator attempts to run a job with that variant, **Then** the job fails
   immediately with an explicit explanation.

### Edge Cases

- What happens when the configured embedding backend and the active graph profile
  disagree on dimension, normalization, or query/document semantics?
- What happens when the local `llama-server` is not running even though local
  mode is preferred for user-facing query embeddings?
- How does the system behave when a reindex job is resumed after the active
  embedding profile changed since the previous run?
- What happens when only part of a node family was reindexed and the operator
  attempts to treat the retrieval surface as fully current?
- How does the system behave when the hosted API is reachable but rate-limited or
  returns partial batch failures?
- What happens when the local runtime oscillates between healthy and unhealthy
  states during live user traffic?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST support at least two embedding backends for this
  feature scope: hosted Jina API and local Jina `llama-server`.
- **FR-002**: The system MUST route user-facing query embeddings through a
  managed local-first policy that prefers local `llama-server` when healthy and
  uses hosted Jina API when the local runtime is unavailable.
- **FR-003**: The system MUST preserve the validated retrieval contract across all
  supported backends, including stable query and document semantics,
  dimensionality, and normalization behavior.
- **FR-004**: The system MUST perform periodic local-runtime health checks while
  user-facing query embeddings are running through hosted API and MUST switch new
  user queries back to local mode only after local health is confirmed.
- **FR-005**: The system MUST write graph embeddings together with lightweight
  profile-aware metadata on the node, including the active profile identifier and
  embedding update timestamp.
- **FR-006**: The system MUST maintain a separate embedding profile record that
  describes the active embedding contract used for a retrieval path.
- **FR-007**: The system MUST prevent one active retrieval path from silently
  mixing incompatible embedding profiles.
- **FR-008**: The system MUST use only the local `llama-server` backend for
  ingestion, seed loading, reindex, and graph-write workflows in `002`.
- **FR-009**: The system MUST support reindex execution that selects only content
  needing update under the target embedding profile unless a force mode is used.
- **FR-010**: The system MUST support a dry-run mode that reports the planned
  reindex scope without changing stored embeddings.
- **FR-011**: The system MUST support resume or restart behavior for long-running
  bulk reindex jobs so already completed work is not repeated unnecessarily.
- **FR-012**: The system MUST report progress and operational summary information
  for reindex jobs, including selected backend, target profile, updated items,
  skipped items, and failed items.
- **FR-013**: The system MUST reject forbidden local embedding variants for this
  project scope.
- **FR-014**: The system MUST ensure that embeddings written into Neo4j can be
  validated after write by dimension and active profile association.
- **FR-015**: The system MUST fail fast when an ingestion, seed-loading, reindex,
  or graph-write workflow cannot reach the required local backend or is
  configured with a forbidden variant.
- **FR-016**: The system MUST record the actual backend used for each user-facing
  query embedding operation.

### Key Entities *(include if feature involves data)*

- **Embedding Backend**: The selected runtime source that computes embeddings for
  ingestion or reindex work, such as hosted Jina API or local `llama-server`.
- **Embedding Profile**: The canonical record describing the active embedding
  contract for a retrieval path, including semantics, dimension, normalization,
  and variant.
- **Reindex Job**: A tracked bulk or partial update operation that evaluates
  graph content, skips current items, updates outdated ones, and reports
  progress.
- **Embedded Content Node**: A graph node that stores an embedding vector,
  embedding update timestamp, and reference to the active embedding profile.

## Assumptions & Open Questions *(mandatory)*

### Assumptions

- **A-001**: The validated retrieval contract remains stable for this feature:
  `Query: ` for query text, `Document: ` for indexed text, normalized vectors,
  and `1024` dimensions.
- **A-002**: The local bulk path is intended for GPU-backed `llama-server`, not
  CPU as a primary embedding backend.
- **A-003**: The lightweight embedding metadata model from `001` remains in
  place: node-level embedding fields plus a separate `EmbeddingProfile`.
- **A-004**: Hosted Jina API remains the preferred daytime or small-batch mode,
  while local `llama-server` remains the preferred backend for user-facing query
  embeddings whenever it is healthy.
- **A-005**: `Q8` is the default local variant for this feature, while `F16`
  remains a comparison or fallback mode and `XXS` stays forbidden.
- **A-006**: The first implementation stores reindex resume state in a local
  file-backed operational store, not in Neo4j domain nodes.
- **A-007**: For `002`, a node family is considered fully current only when all
  nodes in the selected scope are either updated to the target
  `embedding_profile_id` with the expected dimension or explicitly skipped by
  the scope/filter rules.
- **A-008**: Automatic backend switching applies only to user-facing query
  embeddings. Ingestion, seed-loading, reindex, and graph-write workflows remain
  local-only.

### Open Questions

- None for the first implementation slice of `002`.

## Scope Boundary *(mandatory)*

- `002` includes local-first failover for user-facing query embeddings,
  profile-aware graph writes, local-only ingestion/reindex behavior, safe
  reindex behavior, dry-run support, resume behavior, and operational reporting.
- `002` does not introduce a new user-facing Telegram capability by itself.
- `002` does not replace Neo4j with a separate vector database.
- `002` does not expand the domain beyond the `001` chatbot scope.

## Evidence & References *(mandatory for research-backed or time-sensitive work)*

- **Source**: [jina_embeddings_playbook.md](/home/admin2/chat_bot/jina_embeddings_playbook.md)
  **Relevance**: Defines the validated Jina retrieval contract, deployment split,
  and allowed local variants.
  **Date/Freshness**: 2026-03-25
  **Notes**: Consolidates the final embedding decisions for reuse.

- **Source**: [neo4j_playbook.md](/home/admin2/chat_bot/neo4j_playbook.md)
  **Relevance**: Defines the lightweight embedding metadata model, vector index
  expectations, and safe write strategy for large embeddings.
  **Date/Freshness**: 2026-03-25
  **Notes**: Supports profile-aware writes and reindex safety requirements.

- **Source**: [jina_embeddings_playbook.md](/home/admin2/chat_bot/jina_embeddings_playbook.md)
  **Relevance**: Consolidates the benchmark conclusions for `Q8`, `F16`, and
  forbidden `XXS`, plus the validated local and hosted runtime contract.
  **Date/Freshness**: 2026-03-25
  **Notes**: Treated as the canonical summary after archiving raw experiment outputs.

- **Source**: [data-model.md](/home/admin2/chat_bot/specs/001-graph-chatbot-mvp/data-model.md)
  **Relevance**: Defines the lightweight `EmbeddingProfile` model and node-level
  embedding metadata shape already adopted for `001`.
  **Date/Freshness**: 2026-03-25
  **Notes**: This feature extends that model operationally rather than replacing it.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: User-facing query embeddings prefer the local runtime when it is
  healthy, fall back to hosted API when local is unavailable, and switch back to
  local after health recovery without breaking the retrieval contract.
- **SC-002**: A reindex dry run can identify which graph nodes would be updated
  under a target profile without writing any new embeddings.
- **SC-003**: A resumed bulk reindex avoids recomputing already current items for
  the same target profile except where a force mode was explicitly selected.
- **SC-004**: After a successful write, all updated nodes in the target scope can
  be verified to have the expected embedding dimensionality and active profile
  association.
- **SC-005**: Ingestion and reindex workflows fail explicitly when the local
  backend is unavailable rather than silently using hosted API.

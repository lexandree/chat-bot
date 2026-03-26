# Data Model: Embedding runtime integration and safe reindex

## Graph entities (Neo4j)

### EmbeddingProfile
- **Purpose**: Canonical description of the active embedding contract for a
  retrieval path or reindex target.
- **Fields**:
  - `profile_id`
  - `provider`
  - `model`
  - `variant`
  - `dim`
  - `normalized`
  - `query_prefix`
  - `document_prefix`
  - `query_task`
  - `document_task`
  - `active`
  - `created_at`
- **Validation rules**:
  - `dim` must match the vector indexes used for the target retrieval path.
  - `variant` must not be `XXS`.
  - Only one active profile should exist for a given retrieval path unless an
    explicit migration workflow says otherwise.

### EmbeddedContentNode
- **Purpose**: Shared shape for graph nodes that hold retrieval embeddings.
- **Fields**:
  - `embedding_v1`
  - `embedding_updated_at`
  - `embedding_profile_id`
- **Validation rules**:
  - `embedding_v1` length must equal the target profile dimension.
  - `embedding_profile_id` must point to the profile used to generate the vector.
  - The node must not be treated as current under a different profile without a
    reindex event.

### UserQuery
- **Purpose**: Query anchor that uses the query-side embedding contract.
- **Fields**:
  - `query_id`
  - `raw_text`
  - `normalized_text`
  - `language_tags`
  - `source_channel`
  - `created_at`
  - `embedding_v1`
  - `embedding_updated_at`
  - `embedding_profile_id`

### KnowledgeSource
- **Purpose**: Provenance anchor that uses the document-side embedding contract.
- **Fields**:
  - `source_id`
  - `source_type`
  - `source_uri_or_ref`
  - `title`
  - `published_at`
  - `imported_at`
  - `extractor_version`
  - `freshness_status`
  - `embedding_v1`
  - `embedding_updated_at`
  - `embedding_profile_id`

### LegalNorm / Procedure / Requirement / Benefit / Authority / ObservationClaim
- **Purpose**: Embedded graph content participating in retrieval and graph
  expansion.
- **Fields**:
  - domain identifier
  - domain attributes already defined in `001`
  - `embedding_v1`
  - `embedding_updated_at`
  - `embedding_profile_id`
- **Validation rules**:
  - Each embedded node must be attributable to one active profile at write time.

## Operational entities

### EmbeddingBackendConfig
- **Purpose**: Selected runtime mode and connection parameters for an embedding
  run.
- **Fields**:
  - `backend_name`
  - `routing_policy`
  - `base_url`
  - `model_name_or_alias`
  - `timeout_seconds`
  - `batch_size`
  - `enabled`
- **Validation rules**:
  - User-facing query embeddings may use a managed failover policy.
  - Graph-write workflows must resolve to local backend only.

### InteractiveBackendState
- **Purpose**: Track the current health and effective routing target for
  user-facing query embeddings.
- **Fields**:
  - `preferred_backend`
  - `effective_backend`
  - `local_health_status`
  - `last_health_check_at`
  - `consecutive_successes`
  - `consecutive_failures`
- **Validation rules**:
  - `effective_backend` may switch only between requests, not mid-request.
  - Return-to-local requires confirmed health, not a single optimistic probe.

### ReindexJob
- **Purpose**: Tracked operational run for bulk or partial embedding updates.
- **Fields**:
  - `job_id`
  - `target_profile_id`
  - `backend_name`
  - `scope_selector`
  - `status`
  - `dry_run`
  - `force_rewrite`
  - `created_at`
  - `started_at`
  - `updated_at`
  - `finished_at`
  - `processed_count`
  - `updated_count`
  - `skipped_count`
  - `failed_count`
  - `resume_cursor`
- **Validation rules**:
  - `target_profile_id` must reference a valid `EmbeddingProfile`.
  - `resume_cursor` must be sufficient to continue without recomputing already
    completed work unnecessarily.

### ReindexItemState
- **Purpose**: Optional per-item operational progress record for resumable bulk
  jobs.
- **Fields**:
  - `job_id`
  - `entity_type`
  - `entity_id`
  - `previous_profile_id`
  - `target_profile_id`
  - `state`
  - `last_error`
  - `updated_at`

### ReindexStateStore
- **Purpose**: File-backed operational persistence for `ReindexJob` and
  `ReindexItemState` during the first implementation of `002`.
- **Fields**:
  - `store_path`
  - `format_version`
  - `last_checkpoint_at`
- **Validation rules**:
  - The store must remain outside the canonical graph domain model.
  - The store must be sufficient to resume a job without recomputing completed
    items unnecessarily.

## Relationships

- `(:UserQuery)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:KnowledgeSource)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:LegalNorm)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:Procedure)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:Requirement)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:Benefit)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:Authority)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:ObservationClaim)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`

## State transitions

### ReindexJob lifecycle
- `planned` -> `running`
- `running` -> `paused`
- `running` -> `completed`
- `running` -> `failed`
- `paused` -> `running`

### ReindexItemState lifecycle
- `pending` -> `skipped`
- `pending` -> `completed`
- `pending` -> `failed`
- `failed` -> `completed`

## Derived views and validation

- A retrieval path must not mix multiple active `embedding_profile_id` values.
- A node is considered current when its `embedding_profile_id` matches the target
  profile of the ingestion or reindex run and its vector length matches the
  target profile dimension.
- A node family is considered fully current only when every node in the selected
  scope is current or explicitly excluded by scope/filter rules.
- Dry-run reporting must identify which nodes are current, outdated, missing, or
  invalid for the target profile.
- Operational resume state must not alter the canonical domain meaning of graph
  nodes.
- User-facing backend failover must record the effective backend used for each
  query embedding operation.

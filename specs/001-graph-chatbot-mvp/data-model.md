# Data Model: Multilingual graph chatbot MVP

## Graph domain entities (Neo4j)

### EmbeddingProfile
- **Purpose**: Canonical description of the active embedding contract used for a
  retrieval index or reindex cycle.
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
  - Exactly one profile should be active for a given retrieval path in `001`.
  - `XXS` variants are not allowed.

### UserQuery
- **Purpose**: Normalized representation of a user question or recurring phrasing.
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
- **Validation rules**:
  - Must preserve original text or source reference.
  - Must record at least one language tag when available.
  - `embedding_profile_id` must point to the active retrieval contract for the
    index where `embedding_v1` is used.

### PersonStatus
- **Purpose**: Represents the user's relevant life or legal situation.
- **Fields**:
  - `status_id`
  - `name`
  - `description`
  - `applicability_scope`
  - `valid_from`
  - `valid_to`

### LegalNorm
- **Purpose**: Canonical legal rule or paragraph.
- **Fields**:
  - `norm_id`
  - `title`
  - `citation_label`
  - `summary`
  - `jurisdiction`
  - `valid_from`
  - `valid_to`
  - `trust_state`
  - `embedding_v1`
  - `embedding_updated_at`
  - `embedding_profile_id`

### Procedure
- **Purpose**: Structured action path a user may need to complete.
- **Fields**:
  - `procedure_id`
  - `name`
  - `summary`
  - `required_inputs`
  - `expected_outcome`
  - `trust_state`
  - `embedding_v1`
  - `embedding_updated_at`
  - `embedding_profile_id`

### Requirement
- **Purpose**: Eligibility condition, prerequisite, or constraint.
- **Fields**:
  - `requirement_id`
  - `name`
  - `description`
  - `condition_type`
  - `trust_state`
  - `embedding_v1`
  - `embedding_updated_at`
  - `embedding_profile_id`

### Benefit
- **Purpose**: Outcome, entitlement, or support result available to the user.
- **Fields**:
  - `benefit_id`
  - `name`
  - `description`
  - `category`
  - `trust_state`
  - `embedding_v1`
  - `embedding_updated_at`
  - `embedding_profile_id`

### Authority
- **Purpose**: Office or institution responsible for the rule or procedure.
- **Fields**:
  - `authority_id`
  - `name`
  - `authority_type`
  - `location_scope`
  - `contact_reference`
  - `embedding_v1`
  - `embedding_updated_at`
  - `embedding_profile_id`

### KnowledgeSource
- **Purpose**: Provenance anchor for imported content.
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

### ObservationClaim
- **Purpose**: Reviewable claim derived from community discussion or extraction.
- **Fields**:
  - `claim_id`
  - `claim_text`
  - `claim_type`
  - `confidence`
  - `trust_state`
  - `created_at`
  - `expires_at`
  - `embedding_v1`
  - `embedding_updated_at`
  - `embedding_profile_id`

### AnswerPattern
- **Purpose**: Reusable answer structure tied to a topic or procedure.
- **Fields**:
  - `pattern_id`
  - `topic_label`
  - `response_template`
  - `usage_count`
  - `trust_state`

## Transactional entities (PostgreSQL)

### UserAccount
- **Purpose**: Telegram user identity and access scope.
- **Fields**:
  - `user_id`
  - `telegram_id`
  - `display_name`
  - `language_preference`
  - `created_at`
  - `last_seen_at`

### GroupMembership
- **Purpose**: Tracks whether the user belongs to the supported group context.
- **Fields**:
  - `membership_id`
  - `user_id`
  - `group_id`
  - `membership_state`
  - `observed_at`

### ConversationMemory
- **Purpose**: Retained per-user contextual memory used for follow-up answers.
- **Fields**:
  - `memory_id`
  - `user_id`
  - `memory_scope`
  - `memory_text`
  - `compression_state`
  - `created_at`
  - `updated_at`
  - `deleted_at`
- **Validation rules**:
  - Must be scoped to one user.
  - Must support soft-delete and hard-delete workflow.

### ReviewTask
- **Purpose**: Operational review workflow for candidate claims.
- **Fields**:
  - `review_task_id`
  - `claim_id`
  - `assigned_reviewer`
  - `status`
  - `decision`
  - `decision_note`
  - `created_at`
  - `resolved_at`

### EvaluationCase
- **Purpose**: Regression and quality benchmark for answer behavior.
- **Fields**:
  - `case_id`
  - `prompt_text`
  - `expected_topic`
  - `expected_constraints`
  - `success_outcome`
  - `language`
  - `created_at`

## Relationships

- `(:UserQuery)-[:MAPPED_TO]->(:Procedure)`
- `(:UserQuery)-[:MAPPED_TO]->(:LegalNorm)`
- `(:UserQuery)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:UserQuery)-[:SIMILAR_TO]->(:UserQuery)`
- `(:KnowledgeSource)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:LegalNorm)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:Procedure)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:Requirement)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:Benefit)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:Authority)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:ObservationClaim)-[:EMBEDDED_WITH]->(:EmbeddingProfile)`
- `(:PersonStatus)-[:ELIGIBLE_UNDER]->(:LegalNorm)`
- `(:LegalNorm)-[:REQUIRES]->(:Requirement)`
- `(:LegalNorm)-[:PROVIDES]->(:Benefit)`
- `(:Procedure)-[:ADMINISTERED_BY]->(:Authority)`
- `(:Procedure)-[:REQUIRES]->(:Requirement)`
- `(:Benefit)-[:ADMINISTERED_BY]->(:Authority)`
- `(:ObservationClaim)-[:DERIVED_FROM]->(:KnowledgeSource)`
- `(:ObservationClaim)-[:ABOUT]->(:Procedure)`
- `(:ObservationClaim)-[:ABOUT]->(:LegalNorm)`
- `(:AnswerPattern)-[:DERIVED_FROM]->(:LegalNorm)`
- `(:AnswerPattern)-[:DERIVED_FROM]->(:Procedure)`
- `(:LegalNorm)-[:SUPPORTED_BY]->(:KnowledgeSource)`
- `(:Procedure)-[:SUPPORTED_BY]->(:KnowledgeSource)`

## State transitions

### ObservationClaim trust state
- `draft` -> `verified`
- `draft` -> `rejected`
- `verified` -> `deprecated`

### ConversationMemory lifecycle
- `active` -> `compressed`
- `active` -> `deleted`
- `compressed` -> `deleted`

### GroupMembership lifecycle
- `active` -> `left`
- `active` -> `removed`
- `left` or `removed` triggers memory cleanup policy

## Derived views and validation

- Trusted answer generation must only use graph elements whose trust state is
  compatible with citation as current guidance.
- `001` uses a lightweight embedding metadata model: store only
  `embedding_v1`, `embedding_updated_at`, and `embedding_profile_id` on content
  nodes, while the full embedding contract lives in `EmbeddingProfile`.
- A single active retrieval path must not mix multiple `embedding_profile_id`
  values in one index or one retrieval call.
- Every substantive legal or procedural node used in an answer must have a
  provenance path to at least one `KnowledgeSource`.
- Every imported community claim must be traceable to a source artifact before it
  can enter reviewer workflow.

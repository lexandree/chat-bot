# Data Model: Bulk knowledge enrichment

## Graph entities (Neo4j)

### SourceDocument
- **Purpose**: Canonical source anchor for one law, official guidance page, or
  similarly formal document selected for bulk enrichment.
- **Fields**:
  - `source_id`
  - `source_type`
  - `title`
  - `jurisdiction`
  - `language`
  - `source_uri_or_ref`
  - `published_at`
  - `effective_from`
  - `retrieved_at`
  - `freshness_note`
  - `checksum`
- **Validation rules**:
  - `source_type` must remain within the allowed first-slice source families.
  - For the first slice, `source_type` must resolve to either `law` or
    `official_guidance`.
  - `source_uri_or_ref` must be sufficient to locate the original material.

### SourceFragment
- **Purpose**: Bounded excerpt or chunk from a `SourceDocument` used for
  grounding extracted candidates.
- **Fields**:
  - `fragment_id`
  - `source_id`
  - `ordinal`
  - `text`
  - `start_ref`
  - `end_ref`
  - `language`
  - `checksum`
- **Validation rules**:
  - Each fragment must belong to exactly one `SourceDocument`.
  - A fragment used for trusted promotion must remain reproducible from the
    source document.

### CandidateEntity
- **Purpose**: Reviewable extracted entity that helps link source-grounded
  claims into the graph.
- **Fields**:
  - `candidate_entity_id`
  - `entity_type`
  - `canonical_name`
  - `aliases`
  - `language`
  - `run_id`
  - `review_state`
  - `created_at`
- **Validation rules**:
  - `review_state` must not imply trusted use by default.
  - Entity identity must remain attributable to the originating run.

### CandidateClaim
- **Purpose**: Reviewable source-grounded claim extracted from one or more
  `SourceFragment` records.
- **Fields**:
  - `candidate_claim_id`
  - `claim_type`
  - `claim_text`
  - `normalized_claim_text`
  - `source_confidence`
  - `run_id`
  - `review_state`
  - `created_at`
  - `approved_at`
  - `rejected_at`
- **Validation rules**:
  - A candidate claim must be linked to at least one grounding fragment.
  - `review_state` must stay within controlled transitions such as `pending`,
    `approved`, `rejected`, or `deprecated`.

### EnrichmentRun
- **Purpose**: Operational record for one bounded bulk enrichment execution.
- **Fields**:
  - `run_id`
  - `run_name`
  - `status`
  - `runtime_contour`
  - `effective_llm_backend`
  - `effective_embedding_backend`
  - `llm_model_id`
  - `embedding_model_id`
  - `extraction_policy_version`
  - `source_scope_ref`
  - `created_at`
  - `started_at`
  - `updated_at`
  - `finished_at`
  - `processed_count`
  - `skipped_count`
  - `failed_count`
  - `resume_cursor`
- **Validation rules**:
  - `runtime_contour` must be one of the approved operational contours.
  - The run record must persist even if execution fails part-way.

### ValidationQuestionSet
- **Purpose**: Fixed question set used for the vertical validation slice.
- **Fields**:
  - `question_set_id`
  - `name`
  - `source_strategy`
  - `scope_note`
  - `created_at`
  - `version`
- **Validation rules**:
  - The question set used for comparison must remain fixed for one evaluation
    cycle.
  - For the first slice, the question set must be project-local and manually
    curated.

### ValidationQuestion
- **Purpose**: One baseline-vs-enriched evaluation case tied to the selected
  first-slice corpus.
- **Fields**:
  - `question_id`
  - `question_set_id`
  - `prompt_text`
  - `language`
  - `expected_topic`
  - `expected_support_refs`
  - `success_outcome`
- **Validation rules**:
  - A question must be answerable from the selected first-slice corpus or
    intentionally marked as a gap case.

### ValidationRunResult
- **Purpose**: Record of answer-level evaluation for one question under one run
  mode such as `baseline` or `enriched`.
- **Fields**:
  - `validation_result_id`
  - `run_id`
  - `question_id`
  - `mode`
  - `observed_support_refs`
  - `outcome_label`
  - `review_notes`
  - `created_at`
- **Validation rules**:
  - `mode` must distinguish baseline from enriched execution.
  - Results must remain comparable across both modes for the same question set.

## Relationships

- `(:SourceDocument)-[:HAS_FRAGMENT]->(:SourceFragment)`
- `(:EnrichmentRun)-[:PROCESSED]->(:SourceDocument)`
- `(:CandidateEntity)-[:EXTRACTED_IN]->(:EnrichmentRun)`
- `(:CandidateClaim)-[:EXTRACTED_IN]->(:EnrichmentRun)`
- `(:CandidateClaim)-[:GROUNDED_IN]->(:SourceFragment)`
- `(:CandidateClaim)-[:REFERS_TO]->(:CandidateEntity)`
- `(:ValidationQuestionSet)-[:HAS_QUESTION]->(:ValidationQuestion)`
- `(:ValidationRunResult)-[:EVALUATES]->(:ValidationQuestion)`
- `(:ValidationRunResult)-[:FOR_RUN]->(:EnrichmentRun)`

## State transitions

### EnrichmentRun lifecycle
- `planned` -> `running`
- `running` -> `paused`
- `running` -> `completed`
- `running` -> `failed`
- `paused` -> `running`

### Candidate review lifecycle
- `pending` -> `approved`
- `pending` -> `rejected`
- `approved` -> `deprecated`

## Derived views and validation

- Trusted answer support must exclude candidate entities and claims that are not
  in an approved state.
- One run must preserve enough metadata to explain which runtime contour,
  backends, and policy version produced its outputs.
- Baseline-vs-enriched validation must compare the same question set across two
  answer modes.
- Source-grounded claims must remain inspectable down to one or more original
  fragments.
- The first slice must preserve one candidate schema across both runtime
  contours even if actual model outputs differ.

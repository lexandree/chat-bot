# Data Model: LLM-backed legal extraction

## Graph entities (Neo4j)

### LegalAct
- **Purpose**: Canonical top-level legal document such as `AufenthG`, `AsylG`,
  `BeschV`, or later `StAG`.
- **Fields**:
  - `law_code`
  - `title`
  - `jurisdiction`
  - `language`
  - `source_uri_or_ref`
  - `published_at`
  - `valid_from`
  - `valid_to`
  - `current_version`
- **Validation rules**:
  - `law_code` must be unique per current legal act.
  - Current-version resolution must be possible without semantic inference.

### LegalSection
- **Purpose**: Version-aware legal unit resolvable from explicit citations such
  as `§ 4 AufenthG`.
- **Fields**:
  - `section_id`
  - `law_code`
  - `section_ref`
  - `title`
  - `body_text`
  - `valid_from`
  - `valid_to`
  - `version_key`
  - `is_current`
- **Validation rules**:
  - `section_id` must be unique per versioned legal section.
  - A current lookup must resolve to exactly one node unless the query is
    malformed or the corpus is incomplete.

### LegalFragment
- **Purpose**: Bounded fragment of a legal section used for embeddings,
  grounding, and extraction.
- **Fields**:
  - `fragment_id`
  - `section_id`
  - `ordinal`
  - `text`
  - `start_ref`
  - `end_ref`
  - `checksum`
- **Validation rules**:
  - Each fragment must belong to exactly one `LegalSection`.
  - Fragments must preserve a reproducible anchor into the parent section.

### LegalReference
- **Purpose**: Parsed explicit legal reference observed in a section body or
  extraction output before or alongside edge creation.
- **Fields**:
  - `reference_id`
  - `source_section_id`
  - `raw_reference_text`
  - `normalized_reference_text`
  - `target_law_code`
  - `target_section_ref`
  - `reference_type`
  - `resolution_state`
- **Validation rules**:
  - `resolution_state` must distinguish resolved, ambiguous, and unresolved
    references.
  - Parsed references must remain auditable back to the source section text.

### PropositionCandidate
- **Purpose**: Reviewable proposition extracted by an LLM from one or more
  grounded legal fragments.
- **Fields**:
  - `proposition_candidate_id`
  - `proposition_text`
  - `proposition_type`
  - `run_id`
  - `review_state`
  - `created_at`
  - `approved_at`
  - `rejected_at`
- **Validation rules**:
  - The first slice requires proposition text plus proposition type.
  - Proposition candidates must not become trusted by default.

### PropositionSupport
- **Purpose**: Grounding record that ties one proposition candidate to one or
  more source citations and structural parents.
- **Fields**:
  - `support_id`
  - `proposition_candidate_id`
  - `fragment_id`
  - `section_id`
  - `citation_text`
  - `support_role`
- **Validation rules**:
  - Every proposition candidate must have at least one support record.
  - Support must preserve enough information for a reviewer to inspect the
    original legal wording.

### ExtractionRun
- **Purpose**: Operational record for one bounded structural or semantic run.
- **Fields**:
  - `run_id`
  - `run_name`
  - `status`
  - `run_mode`
  - `runtime_contour`
  - `effective_llm_backend`
  - `effective_embedding_backend`
  - `llm_model_id`
  - `embedding_model_id`
  - `prompt_or_policy_version`
  - `created_at`
  - `started_at`
  - `updated_at`
  - `finished_at`
  - `processed_count`
  - `skipped_count`
  - `failed_count`
  - `resume_cursor`
- **Validation rules**:
  - The run must persist even when interrupted.
  - `run_mode` must distinguish structural-only baseline from semantic
    extraction mode where required by evaluation.

### ValidationCaseSet
- **Purpose**: Fixed legal validation set for the first `004` slice.
- **Fields**:
  - `validation_set_id`
  - `name`
  - `scope_note`
  - `created_at`
  - `version`
- **Validation rules**:
  - One evaluation cycle must use one fixed set.

### ValidationCase
- **Purpose**: One legal retrieval or extraction evaluation case.
- **Fields**:
  - `case_id`
  - `validation_set_id`
  - `prompt_text`
  - `case_type`
  - `as_of_date`
  - `expected_support_refs`
  - `expected_outcome`
- **Validation rules**:
  - The first slice must cover direct section cites, amendment/version links,
    and exception/condition references.

### ValidationResult
- **Purpose**: Result of running one validation case under one mode.
- **Fields**:
  - `validation_result_id`
  - `run_id`
  - `case_id`
  - `mode`
  - `observed_support_refs`
  - `outcome_label`
  - `review_notes`
- **Validation rules**:
  - `mode` must separate structural baseline from semantic enrichment results.

## Relationships

- `(:LegalAct)-[:HAS_SECTION]->(:LegalSection)`
- `(:LegalSection)-[:HAS_FRAGMENT]->(:LegalFragment)`
- `(:LegalSection)-[:HAS_REFERENCE]->(:LegalReference)`
- `(:LegalSection)-[:CITES]->(:LegalSection)`
- `(:LegalSection)-[:DEFINES]->(:LegalSection)`
- `(:LegalSection)-[:EXCEPTION_TO]->(:LegalSection)`
- `(:LegalSection)-[:AMENDS]->(:LegalSection)`
- `(:LegalSection)-[:SUPERSEDED_BY]->(:LegalSection)`
- `(:PropositionCandidate)-[:SUPPORTED_BY]->(:PropositionSupport)`
- `(:PropositionSupport)-[:USES_FRAGMENT]->(:LegalFragment)`
- `(:PropositionSupport)-[:USES_SECTION]->(:LegalSection)`
- `(:PropositionCandidate)-[:EXTRACTED_IN]->(:ExtractionRun)`
- `(:ValidationCaseSet)-[:HAS_CASE]->(:ValidationCase)`
- `(:ValidationResult)-[:EVALUATES]->(:ValidationCase)`
- `(:ValidationResult)-[:FOR_RUN]->(:ExtractionRun)`

## State transitions

### ExtractionRun lifecycle
- `planned` -> `running`
- `running` -> `paused`
- `running` -> `completed`
- `running` -> `failed`
- `paused` -> `running`

### Proposition review lifecycle
- `pending` -> `approved`
- `pending` -> `rejected`
- `approved` -> `deprecated`

## Derived views and validation

- Current-version resolution must prefer `is_current = true` unless an `as_of`
  date is provided.
- Traversal must remain bounded by relation whitelist, depth, and total fanout.
- Structural legal lookup must work without LLM inference.
- Proposition candidates must remain reviewable down to fragment-level support.
- The first slice must preserve one proposition contract across runtime
  contours even when outputs differ semantically.
- The first slice does not introduce standalone `Concept` nodes; concept
  normalization remains deferred until after the structural baseline and
  proposition extraction are measured.

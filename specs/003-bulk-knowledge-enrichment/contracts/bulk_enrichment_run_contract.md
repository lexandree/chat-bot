# Contract: Bulk enrichment run

## Purpose

Define the minimum operator-facing contract for launching, tracking, and
auditing one bounded bulk enrichment run in `003`.

## Required run inputs

- `run_name`
- `runtime_contour`
- `source_scope_ref`
- `extraction_policy_version`
- `question_set_ref`
- `mode`
  - expected values:
    - `baseline`
    - `enriched`

## Required run outputs

- `run_id`
- `status`
- `runtime_contour`
- `effective_llm_backend`
- `effective_embedding_backend`
- `llm_model_id`
- `embedding_model_id`
- `processed_count`
- `skipped_count`
- `failed_count`
- `resume_cursor`
- `created_at`
- `updated_at`

## Behavioral rules

- A run must record both the selected runtime contour and the effective
  backends actually used.
- `baseline` mode must evaluate the normal answer path without the new `003`
  enrichment outputs enabled.
- `enriched` mode must evaluate the same question set with the new `003`
  enrichment outputs available.
- Run progress must be resumable or restart-safe for the selected source scope.
- A failed run must still leave behind enough metadata for audit and diagnosis.

## Audit expectations

- An operator or reviewer must be able to identify:
  - which corpus scope the run used
  - which runtime contour was selected
  - which LLM backend and embedding backend actually ran
  - which extraction-policy version produced the outputs
  - whether the run was baseline or enriched

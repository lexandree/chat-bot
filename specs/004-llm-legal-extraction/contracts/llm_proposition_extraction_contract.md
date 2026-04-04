# Contract: LLM proposition extraction

## Purpose

Define the minimum operator-facing contract for the first LLM-backed semantic
extraction slice in `004`.

## Required run inputs

- `run_name`
- `runtime_contour`
- `source_scope_ref`
- `prompt_or_policy_version`
- `validation_set_ref`
- `run_mode`
  - expected values:
    - `structural_baseline`
    - `semantic_enriched`

## Minimum output contract per proposition

- `proposition_text`
- `proposition_type`
- `supporting_source_citations`
- `structural_parent_references`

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

- proposition candidates must remain reviewable and untrusted by default
- every proposition candidate must retain enough support to inspect fragment and
  section grounding
- structurally invalid or weakly grounded outputs must be rejected, isolated, or
  flagged instead of entering trusted support
- the same minimum proposition contract must hold across operator-managed and
  managed contours
- interrupted runs must remain resumable or restart-safe

## Explicitly deferred from the first slice

- learning-to-rank
- cross-encoder reranking
- hypothetical question nodes
- heavy online GDS traversal
- full legal-frame subject or object normalization

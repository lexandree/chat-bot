# Contract: Legal validation

## Purpose

Define the minimum validation contract for comparing the structural legal
baseline against the LLM-backed semantic enrichment layer in `004`.

## Required validation inputs

- `validation_set_id`
- `source_scope_ref`
- `baseline_run_ref`
- `semantic_run_ref`

## Mandatory first-slice case coverage

- direct section cites
- amendment or version links
- exception or condition references

## Required case fields

- `case_id`
- `prompt_text`
- `case_type`
- `expected_support_refs`
- `expected_outcome`
- `as_of_date` where temporal resolution matters

## Required result fields

- `case_id`
- `mode`
  - expected values:
    - `structural_baseline`
    - `semantic_enriched`
- `outcome_label`
- `observed_support_refs`
- `review_notes`

## Behavioral rules

- the same fixed validation set must be used for both compared modes in one
  evaluation cycle
- the baseline comparison point is the structural legal graph baseline, not the
  raw `003` scaffold alone
- validation must remain meaningful without learning-to-rank, cross-encoder
  reranking, hypothetical question nodes, or heavy online GDS traversal
- validation must distinguish retrieval quality from proposition-quality
  improvements where possible

## Review expectations

- reviewers must be able to inspect:
  - which legal reference or question was tested
  - whether the baseline resolved the structural legal context correctly
  - whether semantic enrichment improved usefulness beyond that baseline
  - whether the result remained grounded and reviewable

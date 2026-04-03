# Contract: Enrichment validation

## Purpose

Define the minimum contract for proving whether the first `003` slice improves
grounded answer behavior on a bounded legal-first corpus.

## Validation inputs

- `question_set_id`
- `source_scope_ref`
- `baseline_run_ref`
- `enriched_run_ref`

## Required question fields

- `question_id`
- `prompt_text`
- `language`
- `expected_topic`
- `success_outcome`

## Required result fields

- `question_id`
- `mode`
  - expected values:
    - `baseline`
    - `enriched`
- `outcome_label`
- `observed_support_refs`
- `review_notes`

## Behavioral rules

- The same fixed question set must be used for both baseline and enriched
  comparisons within one validation cycle.
- If no suitable public or pre-existing set exists, a project-local question set
  must be generated and documented before the slice is considered ready.
- The contract does not require identical answer text across runs or models.
- The contract does require that enriched results remain grounded, reviewable,
  and comparable to baseline behavior.
- Validation must yield a clear summary that can support a go/no-go decision for
  further investment in the enrichment approach.

## Review expectations

- Reviewers must be able to inspect:
  - which question was asked
  - which support was observed
  - whether the result improved, regressed, or remained neutral relative to the
    baseline
  - whether the answer remained grounded in the selected corpus

# Quickstart: Bulk knowledge enrichment

## Purpose

Provide the shortest path to validate the first legal-first vertical slice of
`003`: bounded source ingestion, reviewable candidate generation, fixed-question
evaluation, and baseline-vs-enriched comparison.

## Prerequisites

- Python 3.11+
- Running Neo4j instance or AuraDB
- Valid Neo4j credentials available locally
- One bounded Germany-focused corpus for foreigners across multiple residence
  and benefit statuses
- The first-slice source families limited to:
  - laws
  - official guidance pages
- One available runtime contour:
  - operator-managed LLM plus the local Jina `llama-server` embedding path
  - or managed paid LLM plus compatible embedding path
- Real legal XML inputs stored under `data/legal_xml/`

## Preflight

1. Confirm Neo4j is reachable and not paused.
2. Confirm the first-slice corpus contains only laws and allowed official
   guidance materials.
3. Confirm which runtime contour is being used:
   - operator-managed
   - managed paid
4. If the operator-managed contour is used for embeddings, confirm the local
   Jina `llama-server` path is actually available.
5. Confirm the validation question set to be used:
   - the project-local manually curated set for this slice

## Artifact placement conventions

- Keep implementation code for `003` under existing `src/` modules rather than
  creating a separate service.
- Keep real legal corpora under `data/legal_xml/`.
- Keep generated import previews under `data/import_preview/`.
- Keep tests under `tests/unit/`, `tests/integration/`, and `tests/contract/`
  as the corresponding tasks require them.
- Keep the `003` validation fixture at
  `tests/fixtures/legal_enrichment_validation_cases.json`.
- Create new files in place during implementation rather than pre-creating
  scaffolding directories as a separate step.

## Slice 1 workflow

1. Prepare a bounded legal-first source corpus.
   Example import preview command:
   `PYTHONPATH=src python -m ingestion.legal_xml_import --manifest tests/fixtures/legal_xml_import_manifest.json --output data/import_preview/legal_xml_import_preview.json`
2. Prepare the fixed project-local manually curated validation question set for
   that corpus.
3. Run the baseline evaluation path without the new `003` enrichment outputs.
4. Run the enrichment workflow and persist reviewable candidates plus run
   metadata.
5. Run the enriched evaluation path against the same fixed question set.
6. Compare baseline and enriched results and record a go/no-go outcome.

For the first slice, use the dedicated fixture:

- `tests/fixtures/legal_enrichment_validation_cases.json`

Read the result as:

- `go` when the enriched path remains grounded and yields at least the same
  bounded validation coverage as baseline
- `no-go` when the enriched path regresses or does not justify additional
  review and operational cost

Current checked walkthrough result in this branch:

- fixture: `tests/fixtures/legal_enrichment_validation_cases.json`
- `baseline.result_count = 2`
- `enriched.result_count = 2`
- current `go_no_go = go`

Treat this as a bounded implementation sanity check, not as a final product
quality claim.

During enrichment:

- split each legal source into reproducible source fragments before extraction
- persist candidate entities and claims with explicit fragment grounding
- keep all new candidates in `pending` review state until a reviewer promotes
  them

During review and trusted use:

- create review tasks for bulk-produced candidate claims before moderator action
- allow reviewers to approve, reject, or deprecate candidate outputs
- treat only `approved` `003` candidates as eligible trusted support in the
  answer path

## Runtime contour notes

### Managed paid contour

- Use the paid provider for LLM-backed enrichment steps.
- Use a compatible embedding path that preserves the validated embedding
  contract.
- Record the effective provider and model identifiers for the run.

### Operator-managed contour

- The expected planning contour is:
  - LLM on a remote Colab-style or Kaggle-style open-weights GPU runtime
  - embeddings through the home-GPU local Jina `llama-server` path
- Treat Colab and Kaggle as the same operator-managed runtime class for policy
  and metadata purposes.
- Record the effective backend details even if the contour is operator-managed
  and partially manual.
- For notebook access to the home-GPU embedding runtime, use a relay-host
  reverse-SSH pattern so the notebook can keep
  `LLAMA_SERVER_URL=http://127.0.0.1:18080/v1/embeddings` while the actual
  `llama-server` remains on the home machine.

### Local legal load loop

- `PYTHONPATH=src python -m ingestion.load_legal_preview --mode load`
- `PYTHONPATH=src python -m ingestion.load_legal_preview --mode verify`
- `PYTHONPATH=src python -m ingestion.load_legal_preview --mode delete`
- The load step is an idempotent upsert for the source layer and now writes
  embeddings for both `SourceDocument` and `SourceFragment` through the
  local-only Jina-compatible path.

## Validation checks

Confirm that:

- reviewable candidate entities and claims were created
- each claim remains grounded in source fragments
- run metadata identifies the runtime contour and effective backends
- the same question set was used for baseline and enriched comparisons
- the final slice output makes the go/no-go decision legible

## Notes

- This quickstart validates the concept, not just the ingestion mechanics.
- Do not treat unreviewed enrichment outputs as trusted support.
- Do not expand to court explanations or community-derived sources until the
  legal-first slice produces a credible positive signal.

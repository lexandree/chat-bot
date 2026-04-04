# Quickstart: LLM-backed legal extraction

## Purpose

Provide the shortest path to validate the first `004` slice:

1. structural legal graph baseline
2. exact reference resolution
3. bounded traversal
4. LLM-backed proposition extraction
5. baseline-vs-enriched legal evaluation

## Prerequisites

- Python 3.11+
- Running Neo4j instance or AuraDB
- Valid Neo4j credentials available locally or in notebook `.env`
- Existing `003` legal XML workflow available
- Legal XML corpus available under `data/legal_xml/`
- Import preview available under `data/import_preview/legal_xml_import_preview.json`
- One available runtime contour:
  - operator-managed notebook LLM plus local Jina-compatible embeddings
  - or managed paid LLM plus the same graph-write embedding contract

## Runtime policy

- Treat operator-managed Colab or Kaggle execution as the canonical first-pass
  contour for `004`.
- Keep managed paid APIs contract-compatible in parallel, but do not make
  full-corpus paid inference a prerequisite for first-slice validation.
- Use managed APIs first for smoke, fixture, or small-sample runs until the
  extraction contract and notebook workflow are stable enough to justify larger
  token spend.
- For the first `004` slice, the preferred managed smoke path is the fixed
  validation fixture rather than a full-corpus paid run.

## Preflight

1. Confirm Neo4j is reachable and not paused.
2. Confirm notebook or local environment can reach the home-GPU embedding
   runtime if the operator-managed contour is used.
3. Confirm the selected legal corpus includes the laws needed for the first
   structural baseline tests such as exact section references. First-pass
   examples should come from the currently loaded corpus, for example
   `§ 4 AufenthG`.
4. Confirm the validation set includes:
   - direct section cites
   - amendment or version links
   - exception or condition references

## Baseline workflow

1. Load or refresh the legal XML import preview.
   Example:
   `PYTHONPATH=src python -m ingestion.legal_xml_import --manifest tests/fixtures/legal_xml_import_manifest.json --output data/import_preview/legal_xml_import_preview.json`
2. Build or refresh the structural legal graph baseline:
   - legal act hierarchy
   - version-aware sections
   - typed legal references
   - bounded traversal policy
3. Validate exact reference resolution against explicit references such as
   `§ 4 AufenthG`.
4. Run the structural baseline validation set.

## Semantic workflow

1. Run the LLM-backed proposition extraction workflow over the selected legal
   corpus on the operator-managed notebook contour.
   In code, the current application-level entrypoint is
   `run_legal_semantic_validation_cycle()` in `src/bot/main.py`.
2. Persist proposition candidates in `pending` review state.
3. Keep the minimum structured output contract:
   - proposition text
   - proposition type
   - supporting source citations
   - structural parent references
4. Review semantic disposition boundaries before trusting any output:
   - invalid outputs are rejected and remain outside trusted support
   - weakly grounded outputs are flagged and remain untrusted
   - ambiguous or duplicate outputs are isolated and remain auditable
5. Confirm each persisted proposition candidate has:
   - one or more `PropositionSupport` records
   - a linked fragment anchor
   - a linked structural legal parent
   - a pending review task
6. Run the same validation set in semantic-enriched mode.
7. If a managed paid contour is available, run only a bounded smoke or fixture
   pass until there is a reason to spend full-corpus token budget.
8. Apply the first-slice semantic disposition policy:
   - structurally invalid outputs -> reject
   - weakly grounded outputs -> flag
   - ambiguous or duplicate outputs -> isolate

## Operator walkthrough

1. Load or refresh the legal preview corpus.
2. Run the structural baseline validation cycle.
3. Run `run_legal_semantic_validation_cycle()` with the operator-managed
   contour and a notebook-side extractor callable.
4. Inspect:
   - run metadata
   - proposition candidates
   - proposition supports
   - review tasks
   - semantic validation results
5. Only after reviewer approval may semantic candidates flow into trusted answer
   support.

## Managed smoke walkthrough

1. Keep the managed contour bounded to the fixed `004` validation fixture or a
   deliberately smaller subset.
2. Use the same proposition output contract and provenance shape as the
   operator-managed contour.
3. Respect `LEGAL_MANAGED_SMOKE_LIMIT` when planning paid validation runs.
4. Record contour-specific metadata:
   - runtime contour
   - effective LLM backend
   - effective embedding backend
   - LLM model id
   - embedding model id
   - prompt or policy version

## Comparison rules

Compare:

- `structural_baseline`
- `semantic_enriched`

Judge whether semantic enrichment adds value above the structural legal
baseline, not above the raw `003` scaffold alone.

## Notebook-first execution

For operator-managed Colab or Kaggle runs:

- keep `.env` in the project root of the notebook clone
- keep the legal XML files under `data/legal_xml/`
- keep notebook-side `LLAMA_SERVER_URL` pointing to the forwarded local port
- prefer notebook-native execution and notebook progress display over raw
  subprocess-only output

For managed paid API runs:

- keep the same output schema and provenance contract
- prefer small fixtures or sampled corpus slices first
- record the effective provider, model id, and prompt or policy version

## Validation checks

Confirm that:

- exact legal references resolve without LLM inference
- typed legal edges are present for the mandatory first-slice relation set
- traversal follows the bounded policy
- proposition candidates remain reviewable and grounded
- invalid outputs are rejected, weakly grounded outputs are flagged, and
  ambiguous duplicates remain isolated but auditable
- semantic enrichment improves usefulness over the structural baseline where the
  validation set expects it

## Notes

- The first `004` slice is not a full legal reasoning system yet.
- Do not block the first slice on learning-to-rank, cross-encoder reranking,
  hypothetical question nodes, or heavy online GDS traversal.
- Keep the embedding contract from `003` unchanged while replacing the semantic
  extraction layer.

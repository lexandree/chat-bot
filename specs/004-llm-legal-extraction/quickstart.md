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

## Preflight

1. Confirm Neo4j is reachable and not paused.
2. Confirm notebook or local environment can reach the home-GPU embedding
   runtime if the operator-managed contour is used.
3. Confirm the selected legal corpus includes the laws needed for the first
   structural baseline tests such as exact section references.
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
   `§ 6 StAG`.
4. Run the structural baseline validation set.

## Semantic workflow

1. Run the LLM-backed proposition extraction workflow over the selected legal
   corpus.
2. Persist proposition candidates in `pending` review state.
3. Keep the minimum structured output contract:
   - proposition text
   - proposition type
   - supporting source citations
   - structural parent references
4. Run the same validation set in semantic-enriched mode.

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

## Validation checks

Confirm that:

- exact legal references resolve without LLM inference
- typed legal edges are present for the mandatory first-slice relation set
- traversal follows the bounded policy
- proposition candidates remain reviewable and grounded
- semantic enrichment improves usefulness over the structural baseline where the
  validation set expects it

## Notes

- The first `004` slice is not a full legal reasoning system yet.
- Do not block the first slice on learning-to-rank, cross-encoder reranking,
  hypothetical question nodes, or heavy online GDS traversal.
- Keep the embedding contract from `003` unchanged while replacing the semantic
  extraction layer.

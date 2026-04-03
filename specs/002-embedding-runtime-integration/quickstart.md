# Quickstart: Embedding runtime integration and safe reindex

## Purpose

Provide the shortest path to validate local-first user-query failover, local-only
graph writes, and a profile-aware reindex workflow.

## Prerequisites

- Python 3.11+
- Running Neo4j instance or AuraDB
- Valid Neo4j credentials available locally
- `ENABLE_EMBEDDING_ROUTER=true` when validating runtime routing behavior
- Either:
  - hosted Jina API access
  - or running local Jina `llama-server`

## Preflight

1. Confirm Neo4j is reachable and not paused.
2. Confirm the active vector indexes use `1024` dimensions.
3. Confirm which workflow is being validated:
   - user-facing query embeddings with `prefer_local_with_api_failover`
   - ingestion or reindex with `local_only`
4. If local runtime is expected, confirm `llama-server` is actually running.
5. If interactive failover is being validated, confirm `JINA_API_KEY` is set.

## User-query failover validation

1. Start with a healthy local `llama-server`.
2. Run a user-query embedding request and confirm the effective backend is local.
3. Simulate local unavailability and run a new user-query request.
4. Confirm the request resolves through hosted Jina API and records the actual
   backend used.
5. Restore the local runtime and confirm health checks switch subsequent user
   queries back to local mode.
6. Confirm the response path or query record exposes the effective backend used.

## Local-only graph-write validation

1. Start local `llama-server` with the validated Jina `Q8` profile.
2. Verify `/v1/embeddings` responds for both:
   - `Query: ...`
   - `Document: ...`
3. Run ingestion or seed embedding in local-only mode.
4. Confirm written nodes receive the expected profile metadata and `1024`
   dimensional vectors.
5. Confirm the workflow fails explicitly if local runtime is unavailable.
6. Confirm hosted API is not used as fallback for document or seed writes.

## Reindex dry-run validation

1. Select a target profile.
2. Run reindex in dry-run mode.
3. Confirm the report distinguishes:
   - current items
   - outdated items
   - missing items
   - invalid items
4. Confirm no graph embeddings were changed.

## Reindex resume validation

1. Start a scoped reindex job.
2. Interrupt it after partial progress.
3. Resume the job.
4. Confirm previously completed items are not recomputed unnecessarily for the
   same target profile.

## Validation queries

Use Neo4j checks to confirm:

- vector indexes are online and use `1024`
- updated nodes share one target `embedding_profile_id`
- `EmbeddingProfile` reflects the selected runtime contract
- `EMBEDDED_WITH` links exist for updated nodes

## Notes

- Large vector writes should use a direct Neo4j driver or Aura `query/v2`.
- MCP is optional developer tooling and is not required for the quickstart path.
- Do not assume local `llama-server` is running unless it was confirmed for the
  current session.
- Do not use hosted API as fallback for graph-write workflows.
- When `ENABLE_EMBEDDING_ROUTER` is false, the local fallback hash path may
  still be used in tests, but that is not the production routing mode.

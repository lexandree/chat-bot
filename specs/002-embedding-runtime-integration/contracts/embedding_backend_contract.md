# Contract: Embedding backend selection and invocation

## Purpose

Define the runtime-facing contract for computing retrieval embeddings in
user-facing failover mode and graph-write local-only mode.

## Supported backend modes

- `jina_api`
- `llama_server_local`

## Selection rules

- User-facing query embeddings use `prefer_local_with_api_failover`.
- Ingestion, seed loading, reindex, and graph writes use `local_only`.
- Backend switching is allowed only for new user-query requests after health
  evaluation, never mid-request.
- Forbidden variants such as `XXS` must fail before embedding work begins.

## Input contract

### Required fields
- `routing_mode`
- `kind`
- `texts`
- `target_profile_id`

### `kind` values
- `query`
- `document`

### Input semantics
- `query` text must use the query retrieval contract.
- `document` text must use the indexed-content retrieval contract.
- The backend contract must preserve normalized `1024`-dimensional vectors.
- `query` requests may resolve to local or hosted backend depending on runtime
  health.
- `document` requests for graph writes must resolve to local backend only.

## Output contract

### Required fields
- `embeddings`
- `dim`
- `normalized`
- `backend_name`
- `routing_mode`
- `profile_id`
- `runtime_metadata`

### Validation expectations
- `dim` must match the target embedding profile.
- `normalized` must match the target embedding profile.
- The number of returned embeddings must match the number of input texts.

## Failure contract

- If the selected backend is unavailable, return an explicit backend error.
- If the selected backend is inconsistent with the target profile, stop without
  writing embeddings.
- If a user-query request cannot reach local backend, it may resolve through
  hosted backend according to `prefer_local_with_api_failover`.
- If a graph-write workflow cannot reach local backend, stop without using
  hosted mode automatically.

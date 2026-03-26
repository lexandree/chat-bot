# Contract: Reindex job execution

## Purpose

Define the operator-visible behavior for profile-aware reindex work.

## Input contract

### Required fields
- `job_id`
- `target_profile_id`
- `backend_name`
- `scope_selector`
- `dry_run`
- `force_rewrite`

### Optional fields
- `resume_from`
- `batch_limit`

## Selection rules

- Reindex is `local_only`; hosted API must not be used for graph-write work.
- Items already current under the target profile should be skipped unless
  `force_rewrite` is enabled.
- Items missing embeddings or using a different profile should be selected.
- Dry-run must evaluate scope without changing graph content.

## Progress contract

The job must report:

- selected backend
- target profile id
- processed item count
- updated item count
- skipped item count
- failed item count
- current state

## Resume contract

- A resumed job must continue from explicit saved progress.
- Already completed work for the same target profile must not be recomputed
  unnecessarily.
- If the target profile changes, the previous resume state must not be reused
  silently.

## Failure contract

- If the target profile is invalid, the job must fail before processing items.
- If the backend is unavailable, the job must fail without rewriting profile
  state for unfinished items.
- If a write succeeds but validation fails, the item must be marked failed and
  reported explicitly.

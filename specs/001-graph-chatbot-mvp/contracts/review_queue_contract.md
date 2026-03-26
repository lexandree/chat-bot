# Contract: Review queue and trust promotion

## Purpose

Define how candidate knowledge moves from extracted observation to trusted support.

## Inputs to review queue

### Candidate claim payload
- `claim_id`
- `claim_text`
- `claim_type`
- `source_reference`
- `source_excerpt_or_locator`
- `confidence`
- `related_entities`
- `created_at`

### Eligibility rules
- Candidate claim must include provenance.
- Candidate claim must identify at least one related topic, norm, or procedure.
- Candidate claim enters the queue as `draft`.

## Reviewer actions

### Approve
- Changes trust state from `draft` to `verified`.
- Requires reviewer identity and review timestamp.
- Allows future answer generation to use the claim as trusted support.

### Reject
- Changes trust state from `draft` to `rejected`.
- Requires a short rejection rationale.
- Prevents the claim from being used as trusted support.

### Deprecate
- Changes trust state from `verified` to `deprecated`.
- Used when guidance was previously trusted but is no longer current.

## Downstream behavior contract

- Only `verified` claims may be used as trusted support in user-facing answers.
- `draft`, `rejected`, and `deprecated` claims must remain available for audit
  but excluded from trusted grounding.
- Review decisions must remain traceable to both reviewer and source evidence.

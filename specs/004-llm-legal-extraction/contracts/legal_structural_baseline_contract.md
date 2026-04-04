# Contract: Legal structural baseline

## Purpose

Define the minimum contract for the structural legal graph baseline that `004`
must provide before LLM-backed semantic enrichment is evaluated.

## Required baseline inputs

- legal corpus scope reference
- explicit citation parsing configuration
- temporal resolution mode
  - expected values:
    - `current_default`
    - `as_of_date`
- traversal policy version

## Required baseline outputs

- exact reference resolution for legal sections such as `§ 6 StAG`
- typed legal edges for the mandatory first-slice relation set
- structural parent hierarchy sufficient for review and explanation
- bounded traversal output under the canonical relation whitelist and depth

## Mandatory typed relations

- `CITES`
- `DEFINES`
- `EXCEPTION_TO`
- `AMENDS`
- `SUPERSEDED_BY`

## Traversal rules

- resolve all explicit legal references
- default online traversal depth `1`
- allow depth `2` only for:
  - `DEFINES`
  - `APPLIES_IF`
  - `REQUIRES`
- keep `EXCEPTION_TO` and `EXCLUDES_IF` as direct high-priority signals, but do
  not recurse through them beyond depth `1`
- use `AMENDS` and `SUPERSEDED_BY` mainly for legal-status or temporal logic
- do not use `SEMANTICALLY_RELATED` for deep online traversal in the first
  `004` slice

## Temporal rules

- current version must be the default resolution target
- if an `as_of` date is provided, the system must resolve against the relevant
  version window instead of silently using the current norm

## Review expectations

- an operator or reviewer must be able to inspect:
  - the resolved legal unit
  - the raw explicit reference text
  - the typed legal edge used
  - the immediate structural parent path

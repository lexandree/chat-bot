# Spec-Kit Git Playbook

## Purpose

This file documents the safest way to iterate on `speckit-*` workflows in this
repository when scripts may overwrite generated artifacts such as `spec.md`,
`plan.md`, or related files.

## Core Rule

Treat bootstrap and setup scripts as potentially destructive. Run them only
under visible git control.

## Safe iteration flow

1. Before running a potentially writing `speckit-*` command:
   - `git status --short`
   - `git diff --stat`
2. If the command may reinitialize or overwrite files, create a checkpoint:
   - preferred:
     - `git add <relevant paths>`
     - `git commit -m "Checkpoint before speckit iteration"`
   - lightweight fallback:
     - `git diff > /tmp/spec-kit-checkpoint.diff`
3. Run the intended command.
4. Immediately inspect the result:
   - `git status --short`
   - `git diff -- <path>`
5. If a file was overwritten unexpectedly:
   - inspect the last good version with:
     - `git show HEAD:<path>`
   - restore or reapply changes deliberately rather than trusting memory alone

## Safety matrix

| Command / Script | Iteration Safety | Why |
|------------------|------------------|-----|
| `check-prerequisites.sh --json --paths-only` | Safe | Read-only path discovery |
| Reading `.specify/templates/*` | Safe | Read-only |
| Reading `spec.md` / `plan.md` / related docs | Safe | Read-only |
| `update-agent-context.sh codex` | Semi-safe | Writes to `AGENTS.md`; usually targeted but still modifies tracked docs |
| `speckit-clarify` | Semi-safe | Intended to update `spec.md` incrementally; low risk if reviewed after each change |
| `setup-plan.sh --json` | Risky | Can overwrite `plan.md` with the template |
| Feature creation / init scripts | Risky | Can create branches and initialize or replace spec artifacts |

## Observed behavior in this repository

The following behaviors were observed directly while working on
`003-bulk-knowledge-enrichment`:

- `/home/admin2/chat_bot/.specify/scripts/bash/setup-plan.sh --json`
  rewrites `specs/<feature>/plan.md` from the template, even when the file was
  already manually filled in.
- `/home/admin2/chat_bot/.specify/scripts/bash/update-agent-context.sh codex`
  updates `/home/admin2/chat_bot/AGENTS.md`.
- `speckit-clarify` style incremental updates are workable for repeated
  iterations, provided each accepted answer is reviewed immediately with
  `git diff -- <spec-file>`.

Treat these as repository-specific facts unless the scripts are changed later.

## Practical rules by workflow

### `/speckit.specify`

- Safe to use for first-time bootstrap.
- Risky to rerun once the spec has been manually evolved.
- Prefer manual sync edits after initial generation.

### `/speckit.clarify`

- Generally safe for iterative refinement.
- Still review every accepted clarification with `git diff -- spec.md`.

### `/speckit.plan`

- Use `setup-plan.sh` only for initial bootstrap of `plan.md`.
- After manual planning work starts, prefer direct edits and sync passes under
  git instead of rerunning the setup script casually.
- In this repository, assume `setup-plan.sh --json` will overwrite an existing
  populated `plan.md` unless proven otherwise.

### `/speckit.tasks`

- Treat initial task generation as bootstrap.
- If rerun later, assume it may rewrite task ordering or file content and check
  the diff immediately.

## Repository-specific command notes

### `setup-plan.sh --json`

- Status: Risky
- Observed effect: rewrites `plan.md` from the template
- Rule: run once for bootstrap, then switch to manual sync edits under git

### `update-agent-context.sh codex`

- Status: Semi-safe
- Observed effect: edits `AGENTS.md`
- Rule: always inspect `git diff -- AGENTS.md` after running it

### `check-prerequisites.sh --json --paths-only`

- Status: Safe
- Observed effect: read-only path discovery
- Rule: safe to rerun during clarify/plan checks

## Recommended git commands

### Inspect before and after

```bash
git status --short
git diff --stat
git diff -- path/to/file
```

### View last committed version of one file

```bash
git show HEAD:path/to/file
```

### Restore one file to HEAD

Use only when you intentionally want to discard all uncommitted changes in that
file.

```bash
git restore -- path/to/file
```

## Preferred operating mode

- Use scaffold/setup scripts once.
- Use git-visible manual sync edits for later iterations.
- Assume any script that says "setup", "init", "create", or "copy template" can
  rewrite files until proven otherwise.

<!--
Sync Impact Report:
- Version change: 0.2.0 -> 1.0.0 (Major rewrite from product-specific architecture rules to repository-wide governance)
- Modified principles:
  - I. Graph-First Ontology -> I. Graph-First Domain Model
  - II. Compounding Knowledge Loop (Human-in-the-Loop) -> II. Human-Validated Legal Knowledge
  - III. Dynamic Agent Swarms -> III. Source Preservation & Traceability
  - IV. Separation of Concerns (Database Layer) -> IV. Separation of Conversational, Orchestration, and Storage Layers
  - V. Intent Mapping & Semantic Bridging -> V. Spec-Driven Delivery and Proportionate Validation
- Added sections:
  - Product & Repository Constraints
  - Workflow & Review
- Removed sections:
  - Language Policy
  - Tech Stack Preferences
  - Engineering Standards
  - Interaction Protocol
- Templates requiring updates:
  - .specify/templates/plan-template.md: ✅ updated
  - .specify/templates/spec-template.md: ✅ updated
  - .specify/templates/tasks-template.md: ✅ updated
  - .specify/templates/agent-file-template.md: ✅ verified, no changes needed
- Follow-up TODOs: None
-->

# Chat Bot Constitution

## Core Principles

### I. Graph-First Domain Model
The product MUST treat the graph model as the primary knowledge representation for
domain reasoning, legal relationships, and retrieval context. Core concepts such
as users, legal norms, authorities, benefits, locations, cases, and observations
MUST be modeled with explicit nodes and relationships rather than being flattened
into prompt text or isolated SQL rows.
Rationale: the chatbot's quality depends on topology-aware retrieval and reasoning,
not only on keyword or vector similarity.

### II. Human-Validated Legal Knowledge
Any legal or procedural knowledge derived by LLMs, extraction pipelines, or agents
MUST remain reviewable and MUST support a verified vs. unverified state. The system
MUST preserve provenance for externally sourced claims and MUST allow human review
before unverified knowledge is treated as trusted guidance.
Rationale: legal-support workflows are high-risk; silent promotion of inferred
knowledge into trusted answers is unacceptable.

### III. Source Preservation & Traceability
Raw inputs MUST be preserved separately from cleaned summaries. Derived documents,
graph facts, and implementation decisions MUST reference their source material and,
when claims are time-sensitive, include the relevant date or freshness note.
Contributors MUST NOT overwrite raw research with polished output.
Rationale: both the repository and the future chatbot need auditable provenance for
facts, interpretations, and recommendations.

### IV. Separation of Conversational, Orchestration, and Storage Layers
The system MUST keep Telegram or chat-channel handlers, agent or LLM orchestration,
graph persistence, and transactional storage in separate modules with clear
interfaces. Neo4j is the authoritative relationship store; SQL storage is for
transactional data such as sessions, users, and logs. Cross-layer shortcuts that
couple chat handlers directly to storage internals MUST be treated as exceptions.
Rationale: this architecture keeps the chatbot evolvable and prevents product logic
from collapsing into handler glue code.

### V. Spec-Driven Delivery and Proportionate Validation
Material changes to product direction, architecture, workflow, or repository
structure MUST begin in specifications and plans before implementation. Every change
MUST include validation proportional to the artifact type: for research/docs,
consistency and source checks; for graph or application code, automated tests and
documented verification steps are mandatory.
Rationale: the repository is still research-heavy, but the target outcome is a real
product and must not evolve by undocumented improvisation.

## Product & Repository Constraints

- Canonical repository documents (`AGENTS.md`, constitution, specs, plans, tasks,
  research summaries) MUST be written in English unless the file is intentionally
  user-facing localized content.
- Filenames for repository artifacts MUST use descriptive `lowercase_with_underscores`.
- Research may live at repository root while the project is still document-first,
  but production code MUST be isolated under dedicated directories such as `src/`,
  `app/`, or service-specific roots, with tests under `tests/`.
- Graph schema, ontology decisions, and entity/relationship semantics MUST be
  documented in specs or research artifacts before they are treated as stable.
- If code is introduced, the same change MUST update `AGENTS.md` and any affected
  templates with the new structure and run/test commands.
- Temporary notes, scratch output, or generated artifacts SHOULD stay outside
  canonical research files or be clearly marked and isolated.

## Workflow & Review

- Before editing existing artifacts, contributors MUST inspect related documents
  that could become inconsistent because of the change.
- Constitution updates MUST include a Sync Impact Report and MUST propagate required
  template or guidance changes in the same change set.
- Plans MUST include a Constitution Check covering graph-model impact, source
  traceability, unresolved assumptions, architectural boundaries, and validation
  strategy.
- Tasks MUST distinguish documentation/research work from implementation work and
  MUST include exact file paths.
- Reviews MUST check constitution compliance, factual consistency across touched
  files, whether time-sensitive claims need refreshed dates or follow-up, and
  whether unverified legal knowledge is clearly marked.

## Governance

This constitution supersedes conflicting local habits for this repository.
Amendments MUST be made in the same change set as any required template or
guidance updates, MUST include a semantic version bump rationale, and MUST record
the impact in the Sync Impact Report. Semantic versioning applies as follows:
MAJOR for incompatible governance changes or principle redefinitions, MINOR for
new principles or materially expanded obligations, PATCH for clarifications that
do not change required behavior. Compliance review is required for every pull
request or equivalent review before merge.

**Version**: 1.0.0 | **Ratified**: 2026-03-20 | **Last Amended**: 2026-03-21

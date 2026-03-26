---

description: "Task list for implementing the multilingual graph chatbot MVP"

---

# Tasks: Multilingual graph chatbot MVP

**Input**: Design documents from `/specs/001-graph-chatbot-mvp/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Validation**: Every task set MUST include validation appropriate to the artifact
type. For document-only work, include consistency/link/review tasks. For code
changes, include automated test tasks whenever code behavior changes.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Document-first**: top-level research docs in repository root, feature docs in `specs/`
- **Implementation**: code in `src/` or `app/`, tests in `tests/`
- Expand paths to match the structure chosen in `plan.md`

## Phase 1: Setup (Shared Context)

**Purpose**: Establish scope, affected files, and validation approach

- [X] T001 Create Python project skeleton and module directories in `src/` and `tests/`
- [X] T002 Add dependency and tool configuration in `pyproject.toml`
- [X] T003 [P] Create environment template for bot, Neo4j, PostgreSQL, and LLM settings in `.env.example`
- [X] T004 [P] Create application settings loader in `src/app/settings.py`
- [X] T005 [P] Create package markers and base module layout in `src/bot/__init__.py`, `src/orchestration/__init__.py`, `src/ingestion/__init__.py`, `src/retrieval/__init__.py`, `src/graph/__init__.py`, `src/memory/__init__.py`, `src/review/__init__.py`, and `src/evaluation/__init__.py`
- [X] T006 Define test configuration and shared fixtures in `tests/conftest.py`

---

## Phase 2: Foundations (Blocking Prerequisites)

**Purpose**: Shared prerequisites that MUST be complete before story-specific work

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T007 Implement SQLAlchemy base metadata and engine/session wiring in `src/app/db.py`
- [X] T008 [P] Implement Neo4j driver/session wiring in `src/graph/neo4j_client.py`
- [X] T009 [P] Create PostgreSQL models for `UserAccount`, `GroupMembership`, `ConversationMemory`, `ReviewTask`, and `EvaluationCase` in `src/app/models.py`
- [X] T010 Create initial SQL migration for transactional tables in `alembic/versions/001_initial_app_tables.py`
- [X] T011 [P] Create Neo4j schema bootstrap for canonical nodes, relationships, constraints, and vector indexes in `src/graph/schema.py`
- [X] T012 [P] Implement provenance and trust-state value objects in `src/graph/types.py`
- [X] T013 Implement core graph repositories for `KnowledgeSource`, `LegalNorm`, `Procedure`, `Requirement`, `Benefit`, `Authority`, and `UserQuery` in `src/graph/repositories.py`
- [X] T014 [P] Implement multilingual embedding service abstraction with versioned vector field support in `src/retrieval/embedding_service.py`
- [X] T015 Define the `001` MVP corpus boundary and benchmark question set for refugee-focused high-frequency procedures and benefits in `tests/fixtures/evaluation_cases.json`
- [X] T016 Implement seed evaluation case loader in `src/evaluation/load_cases.py`
- [X] T017 [P] Add unit tests for settings, database wiring, and graph schema bootstrap in `tests/unit/test_settings.py`, `tests/unit/test_db.py`, and `tests/unit/test_graph_schema.py`
- [X] T018 [P] Add integration test for schema initialization against Neo4j and PostgreSQL in `tests/integration/test_storage_bootstrap.py`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Get a grounded answer in chat (Priority: P1) 🎯 MVP

**Goal**: Deliver a Telegram chatbot that answers multilingual legal/procedural questions with grounded citations and clarification fallback

**Independent Test**: Send representative multilingual questions in the target chat flow and confirm the bot returns grounded answers with citations, or asks a clarification question when evidence is insufficient

### Validation for User Story 1 ⚠️

> **NOTE:** Validation tasks are mandatory. Automated tests are mandatory when
> code behavior changes.

- [X] T019 [P] [US1] Add contract tests for Telegram answer and clarification responses in `tests/contract/test_telegram_chat_contract.py`
- [X] T020 [P] [US1] Add integration test for end-to-end grounded answer flow in `tests/integration/test_answer_flow.py`
- [X] T021 [P] [US1] Add integration test for cross-language retrieval and noisy-input handling in `tests/integration/test_multilingual_retrieval.py`

### Implementation for User Story 1

- [X] T022 [P] [US1] Implement curated document ingestion pipeline with raw artifact references and provenance capture in `src/ingestion/document_ingestion.py`
- [X] T023 [P] [US1] Implement graph upsert logic for canonical legal/procedural entities in `src/ingestion/graph_writer.py`
- [X] T024 [P] [US1] Implement `UserQuery` normalization and persistence in `src/retrieval/query_mapper.py`
- [X] T025 [P] [US1] Implement semantic retrieval over Neo4j vector indexes in `src/retrieval/vector_search.py`
- [X] T026 [US1] Implement graph expansion and citation path builder in `src/retrieval/subgraph_builder.py`
- [X] T027 [US1] Implement answer synthesis service that returns concise guidance plus citations in `src/orchestration/answer_service.py`
- [X] T028 [US1] Implement clarification fallback and uncertainty policy in `src/orchestration/clarification_service.py`
- [X] T029 [US1] Implement Telegram message routing for mentions and replies in `src/bot/handlers/chat.py`
- [X] T030 [US1] Implement chatbot application entrypoint and service composition in `src/bot/main.py`
- [X] T031 [US1] Add evaluation runner for the first 30+ benchmark questions in `src/evaluation/run_benchmark.py`
- [X] T032 [US1] Record seed corpus ingestion and evaluation usage in `specs/001-graph-chatbot-mvp/quickstart.md`
- [X] T033 [US1] Update implementation guidance, runnable commands, and required environment variables in `AGENTS.md`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Maintain safe user memory and chat continuity (Priority: P2)

**Goal**: Add scoped user memory, `/compress`, `/delete`, and membership-based cleanup without leaking context across users

**Independent Test**: Interact as the same user across multiple messages, verify improved follow-up behavior, run `/compress` and `/delete`, then confirm memory behavior changes and group exit cleanup works

### Validation for User Story 2 ⚠️

- [X] T034 [P] [US2] Add contract tests for memory command responses in `tests/contract/test_memory_commands_contract.py`
- [X] T035 [P] [US2] Add integration test for scoped follow-up memory behavior in `tests/integration/test_memory_followups.py`
- [X] T036 [P] [US2] Add integration test for memory deletion and membership cleanup in `tests/integration/test_memory_cleanup.py`

### Implementation for User Story 2

- [X] T037 [P] [US2] Implement conversation memory repository in `src/memory/memory_repository.py`
- [X] T038 [P] [US2] Implement memory summarization/compression service in `src/memory/compression_service.py`
- [X] T039 [US2] Implement memory policy and scope guardrails in `src/memory/memory_policy.py`
- [X] T040 [US2] Integrate memory load/store behavior into answer orchestration in `src/orchestration/memory_orchestrator.py`
- [X] T041 [US2] Implement `/compress` and `/delete` Telegram handlers in `src/bot/handlers/memory_commands.py`
- [X] T042 [US2] Implement group membership synchronization and memory cleanup trigger in `src/bot/membership_sync.py`
- [X] T043 [US2] Add user-isolation checks to prevent cross-user context leakage in `src/memory/isolation_guard.py`
- [X] T044 [US2] Update chatbot composition to wire memory services and command handlers in `src/bot/main.py`

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Review and promote trustworthy knowledge (Priority: P3)

**Goal**: Add a review queue for extracted community claims so only verified claims influence trusted answers

**Independent Test**: Import candidate community claims, review them through approve/reject/deprecate actions, and verify that only verified claims can appear as trusted support in later answers

### Validation for User Story 3 ⚠️

- [X] T045 [P] [US3] Add contract tests for review queue state transitions in `tests/contract/test_review_queue_contract.py`
- [X] T046 [P] [US3] Add integration test for draft-to-verified promotion flow in `tests/integration/test_review_promotion.py`
- [X] T047 [P] [US3] Add integration test proving unverified claims are excluded from trusted answers in `tests/integration/test_trust_state_filtering.py`

### Implementation for User Story 3

- [X] T048 [P] [US3] Implement chat observation import pipeline with provenance requirements in `src/ingestion/chat_observation_ingestion.py`
- [X] T049 [P] [US3] Implement `ObservationClaim` graph repository in `src/review/claim_repository.py`
- [X] T050 [P] [US3] Implement review task repository and workflow persistence in `src/review/review_task_repository.py`
- [X] T051 [US3] Implement review service for approve, reject, and deprecate actions in `src/review/review_service.py`
- [X] T052 [US3] Implement trust-state filters for answer grounding in `src/retrieval/trust_filter.py`
- [X] T053 [US3] Integrate trusted-claim filtering into answer orchestration in `src/orchestration/answer_service.py`
- [X] T054 [US3] Implement moderator-facing review entrypoints in `src/bot/handlers/review_commands.py`
- [X] T055 [US3] Add review workflow examples and validation steps in `specs/001-graph-chatbot-mvp/quickstart.md`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T056 [P] Add regression benchmark assertions for success criteria in `tests/integration/test_benchmark_metrics.py`
- [X] T057 [P] Add observability and structured operational logging in `src/app/logging.py`
- [X] T058 [P] Add evaluation dataset seeds in `tests/fixtures/evaluation_cases.json`
- [ ] T059 Run quickstart walkthrough validation and update `specs/001-graph-chatbot-mvp/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel if team capacity allows
  - Or sequentially in priority order (`US1` -> `US2` -> `US3`)
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Depends on `US1` orchestration flow for memory integration points
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Depends on `US1` answer flow for trusted grounding integration

### Within Each User Story

- Validation tasks must be defined before implementation tasks
- Shared artifacts before dependent artifacts
- Core implementation/content before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked `[P]` can run in parallel
- All Foundational tasks marked `[P]` can run in parallel (within Phase 2)
- All validation tasks for a user story marked `[P]` can run in parallel
- Independent artifact updates within a story marked `[P]` can run in parallel
- Different user stories can be worked on in parallel by different team members after foundations are complete

---

## Parallel Example: User Story 1

```bash
# Launch validation for User Story 1 together:
Task: "Add contract tests for Telegram answer and clarification responses in tests/contract/test_telegram_chat_contract.py"
Task: "Add integration test for end-to-end grounded answer flow in tests/integration/test_answer_flow.py"
Task: "Add integration test for cross-language retrieval and noisy-input handling in tests/integration/test_multilingual_retrieval.py"

# Launch independent artifact updates for User Story 1 together:
Task: "Implement curated document ingestion pipeline with raw artifact references and provenance capture in src/ingestion/document_ingestion.py"
Task: "Implement graph upsert logic for canonical legal/procedural entities in src/ingestion/graph_writer.py"
Task: "Implement UserQuery normalization and persistence in src/retrieval/query_mapper.py"
Task: "Implement semantic retrieval over Neo4j vector indexes in src/retrieval/vector_search.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Run benchmark questions and Telegram answer flow checks
5. Deploy/demo the first grounded-answer chatbot slice

### Incremental Delivery

1. Complete Setup + Foundational -> Foundation ready
2. Add User Story 1 -> Validate grounded answers with citations -> Deploy/Demo
3. Add User Story 2 -> Validate scoped memory and deletion controls -> Deploy/Demo
4. Add User Story 3 -> Validate review queue and trusted-claim filtering -> Deploy/Demo
5. Complete Polish phase -> Re-run benchmark and quickstart walkthrough

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 answer loop
   - Developer B: User Story 2 memory controls
   - Developer C: User Story 3 review workflow
3. Integrate shared orchestration points after each story reaches its checkpoint

---

## Notes

- `[P]` tasks = different files, no dependencies
- `[Story]` label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Validation must match artifact type; code changes require tests
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence

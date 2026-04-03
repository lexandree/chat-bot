# Tasks: Embedding runtime integration and safe reindex

**Input**: Design documents from `/specs/002-embedding-runtime-integration/`
**Prerequisites**: [plan.md](/home/admin2/chat_bot/specs/002-embedding-runtime-integration/plan.md), [spec.md](/home/admin2/chat_bot/specs/002-embedding-runtime-integration/spec.md), [research.md](/home/admin2/chat_bot/specs/002-embedding-runtime-integration/research.md), [data-model.md](/home/admin2/chat_bot/specs/002-embedding-runtime-integration/data-model.md), [contracts/embedding_backend_contract.md](/home/admin2/chat_bot/specs/002-embedding-runtime-integration/contracts/embedding_backend_contract.md), [contracts/reindex_job_contract.md](/home/admin2/chat_bot/specs/002-embedding-runtime-integration/contracts/reindex_job_contract.md)

**Validation**: Code changes require automated tests. Operational paths also require contract checks and a documented walkthrough against the active routing policy or local-only backend mode.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel
- **[Story]**: User story label (`[US1]`, `[US2]`, `[US3]`)
- Every task includes an exact file path

## Phase 1: Setup (Shared Context)

**Purpose**: Confirm the 002 implementation surface and prepare the target files

- [X] T001 Capture the 002 implementation scope and touched modules in `/home/admin2/chat_bot/specs/002-embedding-runtime-integration/plan.md`
- [X] T002 Record validation commands and backend-specific walkthrough expectations in `/home/admin2/chat_bot/specs/002-embedding-runtime-integration/quickstart.md`
- [X] T003 [P] Create missing test directories for contract and integration coverage in `/home/admin2/chat_bot/tests/contract/` and `/home/admin2/chat_bot/tests/integration/`

---

## Phase 2: Foundations (Blocking Prerequisites)

**Purpose**: Add shared runtime/profile plumbing required by all stories

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 Align embedding backend terminology and profile rules in `/home/admin2/chat_bot/src/app/settings.py`
- [X] T005 [P] Add explicit backend mode, profile, and connection settings to `/home/admin2/chat_bot/.env.example`
- [X] T006 [P] Introduce typed embedding profile and backend config models in `/home/admin2/chat_bot/src/retrieval/embedding_profile.py`
- [X] T007 Add config validation for supported backends, forbidden variants, and no-silent-fallback rules in `/home/admin2/chat_bot/src/app/settings.py`
- [X] T008 [P] Extend graph schema support for `EmbeddingProfile` bootstrap and validation helpers in `/home/admin2/chat_bot/src/graph/schema.py`
- [X] T009 [P] Add direct Neo4j write helpers for large embedding payloads in `/home/admin2/chat_bot/src/graph/direct_writer.py`
- [X] T010 Create unit tests for config validation and forbidden variant handling in `/home/admin2/chat_bot/tests/unit/test_settings.py`
- [X] T011 [P] Create unit tests for embedding profile serialization and validation in `/home/admin2/chat_bot/tests/unit/test_embedding_profile.py`
- [X] T012 [P] Create integration tests for `EmbeddingProfile` bootstrap and direct graph writes in `/home/admin2/chat_bot/tests/integration/test_embedding_profile_bootstrap.py`

**Checkpoint**: Runtime config, profile model, and graph write primitives are ready

---

## Phase 3: User Story 1 - Route user queries through managed local-first failover (Priority: P1) 🎯 MVP

**Goal**: Let user-facing query embeddings prefer local `llama-server`, fail over to hosted Jina API when local is unavailable, and switch back to local after health recovery

**Independent Test**: Simulate healthy local runtime, local failure, API fallback, and local recovery; confirm the effective backend changes only between requests and is recorded for each user-query embedding call

### Validation for User Story 1

- [X] T013 [P] [US1] Add contract tests for interactive failover and backend recording in `/home/admin2/chat_bot/tests/contract/test_embedding_backend_contract.py`
- [X] T014 [P] [US1] Add integration tests for local-to-API failover and return-to-local behavior in `/home/admin2/chat_bot/tests/integration/test_query_embedding_failover.py`
- [X] T015 [P] [US1] Add integration assertions for effective-backend metadata emission in `/home/admin2/chat_bot/tests/integration/test_query_embedding_failover.py`

### Implementation for User Story 1

- [X] T016 [P] [US1] Split backend-specific clients into `/home/admin2/chat_bot/src/retrieval/jina_api_client.py` and `/home/admin2/chat_bot/src/retrieval/llama_server_client.py`
- [X] T017 [US1] Implement interactive routing policy with local-first failover in `/home/admin2/chat_bot/src/retrieval/embedding_backend.py`
- [X] T018 [US1] Add local health-check and recovery hysteresis logic in `/home/admin2/chat_bot/src/retrieval/backend_health.py`
- [X] T019 [US1] Refactor query embedding calls to use routing policy and record the effective backend in `/home/admin2/chat_bot/src/retrieval/embedding_service.py`
- [X] T020 [US1] Wire managed query-backend routing into user-facing orchestration in `/home/admin2/chat_bot/src/orchestration/answer_service.py`
- [X] T021 [US1] Surface backend-health and effective-backend metadata in `/home/admin2/chat_bot/src/bot/main.py`
- [X] T022 [US1] Update operational failover and recovery walkthrough in `/home/admin2/chat_bot/specs/002-embedding-runtime-integration/quickstart.md`
- [X] T023 [US1] Sync interactive failover policy and backend-recording guidance in `/home/admin2/chat_bot/AGENTS.md`

**Checkpoint**: User-facing query embeddings fail over cleanly between local and hosted backends and return to local after recovery

---

## Phase 4: User Story 2 - Keep graph embeddings profile-consistent during reindex (Priority: P2)

**Goal**: Add a reindex workflow that selects only missing/outdated content, skips current content by default, and supports dry-run

**Independent Test**: Mark a subset of nodes as current and others as outdated, run dry-run and real reindex, then confirm only non-current nodes are selected and rewritten unless force mode is enabled

### Validation for User Story 2

- [X] T026 [P] [US2] Add contract tests for reindex selection, skip-current, and dry-run behavior in `/home/admin2/chat_bot/tests/contract/test_reindex_job_contract.py`
- [X] T027 [P] [US2] Add integration tests for local-only, profile-consistent reindex writes in `/home/admin2/chat_bot/tests/integration/test_reindex_profile_consistency.py`
- [X] T028 [P] [US2] Add integration tests for local-only enforcement in document ingestion and seed loading in `/home/admin2/chat_bot/tests/integration/test_local_only_graph_writes.py`

### Implementation for User Story 2

- [X] T029 [P] [US2] Add graph queries for selecting current, outdated, missing, and invalid nodes in `/home/admin2/chat_bot/src/graph/reindex_queries.py`
- [X] T030 [US2] Enforce local-only backend selection in `/home/admin2/chat_bot/src/ingestion/document_ingestion.py`
- [X] T031 [US2] Enforce local-only backend selection in `/home/admin2/chat_bot/src/ingestion/load_seed_data.py`
- [X] T032 [US2] Implement reindex planning, selection logic, and the "fully current" threshold in `/home/admin2/chat_bot/src/ingestion/reindex_planner.py`
- [X] T033 [US2] Implement dry-run reporting and force-rewrite handling in `/home/admin2/chat_bot/src/ingestion/reindex_planner.py`
- [X] T034 [US2] Implement local-only reindex execution that rewrites only selected nodes in `/home/admin2/chat_bot/src/ingestion/reindex_service.py`
- [X] T035 [P] [US2] Add profile-consistency validation helpers and graph verification queries in `/home/admin2/chat_bot/src/graph/profile_validation.py`
- [X] T036 [US2] Expose operator-facing reindex entrypoints in `/home/admin2/chat_bot/src/ingestion/reindex_cli.py`
- [X] T037 [US2] Document local-only ingestion, seed loading, dry-run, force mode, and post-write verification in `/home/admin2/chat_bot/specs/002-embedding-runtime-integration/quickstart.md`

**Checkpoint**: Reindex can dry-run and rewrite only the nodes that need the target profile

---

## Phase 5: User Story 3 - Resume and audit a long-running local bulk job (Priority: P3)

**Goal**: Support resumable local bulk jobs with progress reporting and auditable per-run state

**Independent Test**: Start a local bulk reindex, persist progress, resume after interruption, and confirm already completed items are skipped while counts and errors remain inspectable

### Validation for User Story 3

- [X] T038 [P] [US3] Add integration tests for resume and progress reporting in `/home/admin2/chat_bot/tests/integration/test_reindex_resume.py`
- [X] T039 [P] [US3] Add unit tests for operational state transitions and summaries in `/home/admin2/chat_bot/tests/unit/test_reindex_state.py`

### Implementation for User Story 3

- [X] T040 [P] [US3] Create a file-backed operational state store for reindex jobs in `/home/admin2/chat_bot/src/ingestion/reindex_state_store.py`
- [X] T041 [US3] Implement `ReindexJob` and `ReindexItemState` tracking models in `/home/admin2/chat_bot/src/ingestion/reindex_state.py`
- [X] T042 [US3] Extend reindex execution with checkpoint persistence and resume cursor handling in `/home/admin2/chat_bot/src/ingestion/reindex_service.py`
- [X] T043 [US3] Add progress summaries, failure capture, and audit output generation in `/home/admin2/chat_bot/src/ingestion/reindex_reporting.py`
- [X] T044 [US3] Enforce local-only backend, forbidden-variant failure, and profile-change-on-resume checks in `/home/admin2/chat_bot/src/ingestion/reindex_service.py`
- [X] T045 [US3] Add local bulk operator workflow examples to `/home/admin2/chat_bot/specs/002-embedding-runtime-integration/quickstart.md`

**Checkpoint**: Long-running local bulk jobs can resume safely and report auditable progress

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Finish cross-story operational quality and final walkthroughs

- [X] T046 [P] Refresh embedding runtime decisions and reindex notes in `/home/admin2/chat_bot/jina_embeddings_playbook.md`
- [X] T047 [P] Refresh Neo4j write-path and profile-verification notes in `/home/admin2/chat_bot/neo4j_playbook.md`
- [X] T048 [P] Update the preflight sequence for backend and Aura checks in `/home/admin2/chat_bot/operations_checklist.md`
- [X] T049 Run the end-to-end walkthrough for interactive failover and local-only graph-write flows in `/home/admin2/chat_bot/specs/002-embedding-runtime-integration/quickstart.md`
- [X] T050 Mark completed implementation tasks and capture any follow-up items in `/home/admin2/chat_bot/specs/002-embedding-runtime-integration/tasks.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1: Setup**: no dependencies
- **Phase 2: Foundations**: depends on Phase 1 and blocks all user stories
- **Phase 3: US1**: depends on Phase 2 and is the recommended MVP slice
- **Phase 4: US2**: depends on Phase 2 and reuses US1 backend/profile plumbing
- **Phase 5: US3**: depends on Phase 4 because resume/audit extends reindex execution
- **Phase 6: Polish**: depends on all desired stories

### User Story Dependencies

- **US1 (P1)**: starts after Foundations; no dependency on other stories
- **US2 (P2)**: starts after Foundations but is easier after US1 because it reuses backend dispatch and profile writes
- **US3 (P3)**: depends on US2 reindex workflow

### Within Each User Story

- Contract and integration tests should be written before or alongside implementation
- Backend/profile primitives must exist before ingestion and reindex integration
- Reindex planning must exist before resume and reporting layers

### Parallel Opportunities

- `T005`, `T006`, `T008`, and `T009` can run in parallel during Foundations
- `T013` and `T014` can run in parallel for US1 validation
- `T016` and `T018` can run in parallel before US1 routing tasks converge
- `T026`, `T027`, and `T028` can run in parallel for US2 validation
- `T029` and `T035` can run in parallel before the reindex service is completed
- `T038` and `T039` can run in parallel for US3 validation
- `T040` and `T041` can run in parallel before resume logic is integrated
- `T046`, `T047`, and `T048` can run in parallel in the Polish phase

---

## Parallel Example: User Story 1

```bash
# Validation in parallel
Task: "Add contract tests for interactive failover and backend recording in tests/contract/test_embedding_backend_contract.py"
Task: "Add integration tests for local-to-API failover and return-to-local behavior in tests/integration/test_query_embedding_failover.py"
Task: "Add integration assertions for effective-backend metadata emission in tests/integration/test_query_embedding_failover.py"

# Independent implementation in parallel
Task: "Split backend-specific clients into src/retrieval/jina_api_client.py and src/retrieval/llama_server_client.py"
Task: "Add local health-check and recovery hysteresis logic in src/retrieval/backend_health.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundations
3. Complete Phase 3: User Story 1
4. Validate local-first failover and backend recording independently
5. Stop before reindex if only the backend integration slice is needed

### Incremental Delivery

1. Setup + Foundations
2. Add US1 and validate local-first interactive failover
3. Add US2 and validate local-only dry-run plus skip-current reindex
4. Add US3 and validate resume/audit for local bulk jobs
5. Finish with playbook and quickstart updates

### Parallel Team Strategy

1. One engineer completes Foundations
2. Then split work:
   - Engineer A: US1 backend/ingestion path
   - Engineer B: US2 planner/query path
   - Engineer C: US3 state/reporting path after US2 stabilizes

---

## Notes

- [P] means different files and no dependency on unfinished tasks
- `[US1]`, `[US2]`, `[US3]` map directly to the feature spec
- No local Jina runtime should be assumed during implementation or validation unless explicitly confirmed by the operator
- Large embedding writes should use the direct Neo4j path, not MCP
- MCP availability is optional and should not be treated as a prerequisite for implementation or validation

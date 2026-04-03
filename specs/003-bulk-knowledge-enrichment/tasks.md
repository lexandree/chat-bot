# Tasks: Bulk knowledge enrichment

**Input**: Design documents from `/specs/003-bulk-knowledge-enrichment/`
**Prerequisites**: [plan.md](/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/plan.md), [spec.md](/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/spec.md), [research.md](/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/research.md), [data-model.md](/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/data-model.md), [contracts/bulk_enrichment_run_contract.md](/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/contracts/bulk_enrichment_run_contract.md), [contracts/enrichment_validation_contract.md](/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/contracts/enrichment_validation_contract.md)

**Validation**: Code changes require automated tests. The first `003` slice also
requires a documented baseline-vs-enriched walkthrough over the fixed
project-local validation question set.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel
- **[Story]**: User story label (`[US1]`, `[US2]`, `[US3]`, `[US4]`)
- Every task includes an exact file path

## Phase 1: Setup (Shared Context)

**Purpose**: Confirm the `003` implementation surface and prepare target files

- [x] T001 Capture the synchronized `003` scope, legal-first assumptions, and runtime contours in `/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/plan.md`
- [x] T002 Record the first-slice validation walkthrough and operator expectations in `/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/quickstart.md`
- [x] T003 [P] Confirm `003` artifact placement conventions and record setup expectations in `/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/quickstart.md`

---

## Phase 2: Foundations (Blocking Prerequisites)

**Purpose**: Add shared schema, configuration, and execution primitives required by all stories

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T004 Align `003` runtime-contour terminology and setting names in `/home/admin2/chat_bot/src/app/settings.py`
- [x] T005 Align `003` candidate labels and review-state terminology in `/home/admin2/chat_bot/src/review/review_service.py`
- [x] T006 Align `003` review-task naming and persistence terminology in `/home/admin2/chat_bot/src/review/review_task_repository.py`
- [x] T007 [P] Add `003` environment and runtime selection settings to `/home/admin2/chat_bot/.env.example`
- [x] T008 [P] Extend graph schema support for `SourceDocument`, `SourceFragment`, `CandidateEntity`, `CandidateClaim`, `EnrichmentRun`, `ValidationQuestionSet`, `ValidationQuestion`, and `ValidationRunResult` in `/home/admin2/chat_bot/src/graph/schema.py`
- [x] T009 [P] Add repository and type support for `003` entities in `/home/admin2/chat_bot/src/graph/types.py` and `/home/admin2/chat_bot/src/graph/repositories.py`
- [x] T010 Implement file-backed run-state storage for `003` enrichment runs in `/home/admin2/chat_bot/src/ingestion/reindex_state_store.py`
- [x] T011 [P] Implement `003` validation question-set fixture loading in `/home/admin2/chat_bot/src/evaluation/load_cases.py`
- [x] T012 [P] Add unit tests for `003` settings, schema bootstrap, and fixture loading in `/home/admin2/chat_bot/tests/unit/test_settings.py`, `/home/admin2/chat_bot/tests/unit/test_graph_schema.py`, and `/home/admin2/chat_bot/tests/unit/test_embedding_benchmark.py`
- [x] T013 [P] Add integration coverage for `003` schema initialization and run metadata persistence in `/home/admin2/chat_bot/tests/integration/test_storage_bootstrap.py` and `/home/admin2/chat_bot/tests/integration/test_embedding_profile_bootstrap.py`

**Checkpoint**: Shared schema, settings, and persistence primitives are ready for story work

---

## Phase 3: User Story 1 - Process a source corpus into reviewable knowledge candidates (Priority: P1) 🎯 MVP

**Goal**: Turn a bounded corpus of laws plus official guidance pages into reviewable, source-grounded candidate entities and claims

**Independent Test**: Run the bounded legal-first corpus through the enrichment flow and confirm that reviewable entities and claims are written with source fragments and no automatic trusted promotion

### Validation for User Story 1

- [x] T014 [P] [US1] Add contract checks for run output shape and source-grounding requirements in `/home/admin2/chat_bot/tests/contract/test_reindex_job_contract.py`
- [x] T015 [P] [US1] Add integration test for legal-first source ingestion and fragment persistence in `/home/admin2/chat_bot/tests/integration/test_local_only_graph_writes.py`
- [x] T016 [P] [US1] Add integration test for reviewable candidate entity and claim persistence in `/home/admin2/chat_bot/tests/integration/test_review_promotion.py`

### Implementation for User Story 1

- [x] T017 [P] [US1] Implement legal-first source document ingestion and source-family validation in `/home/admin2/chat_bot/src/ingestion/document_ingestion.py`
- [x] T018 [P] [US1] Implement source fragment preparation and persistence for laws and official guidance pages in `/home/admin2/chat_bot/src/ingestion/graph_writer.py`
- [x] T019 [US1] Implement bulk extraction orchestration over persisted source fragments in `/home/admin2/chat_bot/src/ingestion/chat_observation_ingestion.py`
- [x] T020 [US1] Implement raw extraction normalization, source-grounding checks, and mapping into `CandidateEntity` and `CandidateClaim` records in `/home/admin2/chat_bot/src/ingestion/chat_observation_ingestion.py`
- [x] T021 [US1] Implement graph repositories for `CandidateEntity` and `CandidateClaim` in `/home/admin2/chat_bot/src/review/claim_repository.py`
- [x] T022 [US1] Integrate normalized candidate persistence with source-fragment and run links in `/home/admin2/chat_bot/src/ingestion/chat_observation_ingestion.py`
- [x] T023 [US1] Enforce pending review state and no-auto-promotion behavior in `/home/admin2/chat_bot/src/review/review_service.py`
- [x] T024 [US1] Document legal-first source preparation and candidate generation workflow in `/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/quickstart.md`

**Checkpoint**: The legal-first corpus produces reviewable entities and claims with source grounding

---

## Phase 4: User Story 2 - Run bulk enrichment reproducibly across available runtime paths (Priority: P2)

**Goal**: Execute the same enrichment workflow through managed paid and operator-managed contours while preserving one schema, one provenance model, and auditable run metadata

**Independent Test**: Run the same bounded corpus through both runtime contours and confirm the run metadata captures effective backends, policy version, and comparable output structure

### Validation for User Story 2

- [x] T025 [P] [US2] Add contract tests for runtime contour and backend metadata capture in `/home/admin2/chat_bot/tests/contract/test_embedding_backend_contract.py`
- [x] T026 [P] [US2] Add integration test for managed-paid contour run metadata in `/home/admin2/chat_bot/tests/integration/test_query_embedding_failover.py`
- [x] T027 [P] [US2] Add integration test for operator-managed contour run metadata, resume safety, and processed/skipped/failed summary capture in `/home/admin2/chat_bot/tests/integration/test_reindex_resume.py`

### Implementation for User Story 2

- [x] T028 [P] [US2] Add `003` runtime contour configuration and validation in `/home/admin2/chat_bot/src/app/settings.py`
- [x] T029 [P] [US2] Implement run record and backend capture models for bulk enrichment in `/home/admin2/chat_bot/src/ingestion/reindex_state.py`
- [x] T030 [US2] Implement runtime-contour selection and backend policy resolution for bulk enrichment in `/home/admin2/chat_bot/src/ingestion/reindex_service.py`
- [x] T031 [US2] Implement contour-aware enrichment run execution and resume handling in `/home/admin2/chat_bot/src/ingestion/reindex_service.py`
- [x] T032 [US2] Implement operator-managed LLM client adapter support in `/home/admin2/chat_bot/src/orchestration/answer_service.py`
- [x] T033 [US2] Integrate runtime contour selection into the answer and extraction path in `/home/admin2/chat_bot/src/orchestration/answer_service.py`
- [x] T034 [US2] Persist effective run metadata, policy versions, and per-run progress summaries including processed, skipped, and failed item counts in `/home/admin2/chat_bot/src/ingestion/reindex_reporting.py`
- [x] T035 [US2] Document managed-paid and Colab-plus-home-GPU contours in `/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/quickstart.md`

**Checkpoint**: Both runtime contours can execute the same enrichment workflow with auditable metadata

---

## Phase 5: User Story 3 - Promote only trustworthy enriched knowledge into active use (Priority: P3)

**Goal**: Make bulk-produced entities and claims reviewable and ensure only approved knowledge can influence trusted answer support

**Independent Test**: Generate reviewable candidates, approve and reject subsets, and confirm only approved outputs participate in trusted retrieval or answer support

### Validation for User Story 3

- [x] T036 [P] [US3] Add contract tests for candidate review-state transitions in `/home/admin2/chat_bot/tests/contract/test_review_queue_contract.py`
- [x] T037 [P] [US3] Add integration test for approval, rejection, and deprecation of bulk-produced claims in `/home/admin2/chat_bot/tests/integration/test_review_promotion.py`
- [x] T038 [P] [US3] Add integration test proving unapproved `003` candidates are excluded from trusted answer support in `/home/admin2/chat_bot/tests/integration/test_trust_state_filtering.py`

### Implementation for User Story 3

- [x] T039 [P] [US3] Extend review task persistence for `003` candidate items in `/home/admin2/chat_bot/src/review/review_task_repository.py`
- [x] T040 [US3] Extend review service actions for `CandidateEntity` and `CandidateClaim` in `/home/admin2/chat_bot/src/review/review_service.py`
- [x] T041 [US3] Add trust-state filtering for `003` candidates in `/home/admin2/chat_bot/src/retrieval/trust_filter.py`
- [x] T042 [US3] Integrate approved `003` candidates into answer grounding in `/home/admin2/chat_bot/src/orchestration/answer_service.py`
- [x] T043 [US3] Add moderator-facing review entrypoints for `003` enrichment outputs in `/home/admin2/chat_bot/src/bot/handlers/review_commands.py`
- [x] T044 [US3] Record reviewer workflow and trust boundary rules in `/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/quickstart.md`

**Checkpoint**: `003` candidates are reviewable and trusted use is gated on approval

---

## Phase 6: User Story 4 - Validate the concept through a bounded end-to-end slice (Priority: P4)

**Goal**: Prove or disprove the enrichment concept with a fixed project-local question set and a baseline-vs-enriched comparison

**Independent Test**: Run the same fixed question set against baseline and enriched modes for the bounded legal-first corpus and confirm the output supports a clear go/no-go decision

### Validation for User Story 4

- [x] T045 [P] [US4] Add contract tests for baseline-vs-enriched validation results in `/home/admin2/chat_bot/tests/contract/test_telegram_chat_contract.py`
- [x] T046 [P] [US4] Add integration test for fixed question-set evaluation and comparable result recording in `/home/admin2/chat_bot/tests/integration/test_benchmark_metrics.py`
- [x] T047 [P] [US4] Add integration test for project-local question-set loading in `/home/admin2/chat_bot/tests/integration/test_answer_flow.py`

### Implementation for User Story 4

- [x] T048 [P] [US4] Define the first curated legal-first validation question set for `003` in `/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/quickstart.md`
- [x] T049 [P] [US4] Create the first project-local `003` validation fixture in `/home/admin2/chat_bot/tests/fixtures/legal_enrichment_validation_cases.json`
- [x] T050 [US4] Extend evaluation loading for baseline and enriched run modes in `/home/admin2/chat_bot/src/evaluation/load_cases.py`
- [x] T051 [US4] Implement baseline-vs-enriched validation runner and result summary in `/home/admin2/chat_bot/src/evaluation/run_benchmark.py`
- [x] T052 [US4] Wire `003` baseline/enriched evaluation entrypoints into `/home/admin2/chat_bot/src/bot/main.py`
- [x] T053 [US4] Document the bounded validation walkthrough and go/no-go reading guide in `/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/quickstart.md`

**Checkpoint**: The first slice can be evaluated end-to-end and yields a go/no-go signal

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Finish cross-story operational quality, docs sync, and walkthrough verification

- [x] T054 [P] Refresh `003` runtime-contour and source-truth guidance in `/home/admin2/chat_bot/AGENTS.md`
- [x] T055 [P] Refresh bulk-enrichment operational checks in `/home/admin2/chat_bot/operations_checklist.md`
- [x] T056 [P] Refresh embedding-equivalence and operator-managed contour notes in `/home/admin2/chat_bot/jina_embeddings_playbook.md`
- [x] T057 [P] Record `003` graph-write and provenance expectations in `/home/admin2/chat_bot/neo4j_playbook.md`
- [x] T058 Run the full `003` quickstart walkthrough and update `/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/quickstart.md`
- [x] T059 Mark completed implementation tasks and capture follow-up items in `/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/tasks.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1: Setup**: no dependencies
- **Phase 2: Foundations**: depends on Phase 1 and blocks all user stories
- **Phase 3: US1**: depends on Phase 2 and is the recommended MVP slice
- **Phase 4: US2**: depends on Phase 2 and reuses US1 ingestion and persistence flow
- **Phase 5: US3**: depends on Phase 3 and Phase 4 because review applies to persisted candidates and run records
- **Phase 6: US4**: depends on Phase 3 and Phase 4, and benefits from US3 when validating trusted-use boundaries
- **Phase 7: Polish**: depends on all desired stories

### User Story Dependencies

- **US1 (P1)**: starts after Foundations; no dependency on other stories
- **US2 (P2)**: starts after Foundations but is easier after US1 because it reuses persisted source and candidate structures
- **US3 (P3)**: depends on US1 candidate persistence and US2 run metadata
- **US4 (P4)**: depends on US1 candidate generation and US2 contour metadata; integrates with US3 if trusted-use validation is included

### Within Each User Story

- Validation tasks should be written before or alongside implementation tasks
- Shared graph schema and persistence primitives must exist before story-specific orchestration
- Candidate generation must exist before review-state and answer-level evaluation
- The fixed question set must exist before the go/no-go walkthrough

### Parallel Opportunities

- `T007`, `T008`, `T009`, `T011`, `T012`, and `T013` can run in parallel during Foundations
- `T014`, `T015`, and `T016` can run in parallel for US1 validation
- `T017`, `T018`, and `T021` can run in parallel before US1 orchestration converges on `T019`-`T022`
- `T025`, `T026`, and `T027` can run in parallel for US2 validation
- `T028` and `T029` can run in parallel before US2 execution is integrated
- `T036`, `T037`, and `T038` can run in parallel for US3 validation
- `T045`, `T046`, and `T047` can run in parallel for US4 validation
- `T048` and `T049` can run in parallel before US4 evaluation wiring
- `T054`, `T055`, `T056`, and `T057` can run in parallel in the Polish phase

---

## Parallel Example: User Story 1

```bash
# Validation in parallel
Task: "Add contract checks for run output shape and source-grounding requirements in tests/contract/test_reindex_job_contract.py"
Task: "Add integration test for legal-first source ingestion and fragment persistence in tests/integration/test_local_only_graph_writes.py"
Task: "Add integration test for reviewable candidate entity and claim persistence in tests/integration/test_review_promotion.py"

# Independent implementation in parallel
Task: "Implement legal-first source document ingestion and source-family validation in src/ingestion/document_ingestion.py"
Task: "Implement source fragment preparation and persistence for laws and official guidance pages in src/ingestion/graph_writer.py"
Task: "Implement graph repositories for CandidateEntity and CandidateClaim in src/review/claim_repository.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundations
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Confirm legal-first source ingestion plus reviewable candidate generation
5. Deploy/demo the first candidate-generation slice if needed

### Incremental Delivery

1. Complete Setup + Foundations
2. Add US1 and validate legal-first candidate generation
3. Add US2 and validate managed-paid vs operator-managed run metadata
4. Add US3 and validate review-state gating for trusted use
5. Add US4 and validate the go/no-go answer-level comparison
6. Finish with playbook and quickstart updates

### Parallel Team Strategy

1. One engineer completes Foundations
2. Then split work:
   - Engineer A: US1 ingestion and candidate persistence
   - Engineer B: US2 runtime contour and run metadata
   - Engineer C: US3 review flow after US1 candidate persistence is stable
   - Engineer D: US4 evaluation path after the validation fixture exists

---

## Notes

- `[P]` means different files and no dependency on unfinished tasks
- `[US1]`, `[US2]`, `[US3]`, and `[US4]` map directly to the feature spec
- The first `003` slice is limited to laws plus official guidance pages
- The first `003` slice uses entities plus claims as the minimum candidate schema
- The first `003` validation set is project-local and manually curated
- The first `003` validation fixture lives in `/home/admin2/chat_bot/tests/fixtures/legal_enrichment_validation_cases.json`
- `/home/admin2/chat_bot/specs/003-bulk-knowledge-enrichment/quickstart.md` is cumulative and should be updated incrementally across setup, story phases, and final walkthrough polish
- Operator-managed planning assumes a Colab-style LLM contour plus home-GPU Jina embeddings

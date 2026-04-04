# Tasks: LLM-backed legal extraction

**Input**: Design documents from `/specs/004-llm-legal-extraction/`
**Prerequisites**: [plan.md](/home/admin2/chat_bot/specs/004-llm-legal-extraction/plan.md), [spec.md](/home/admin2/chat_bot/specs/004-llm-legal-extraction/spec.md), [research.md](/home/admin2/chat_bot/specs/004-llm-legal-extraction/research.md), [data-model.md](/home/admin2/chat_bot/specs/004-llm-legal-extraction/data-model.md), [contracts/legal_structural_baseline_contract.md](/home/admin2/chat_bot/specs/004-llm-legal-extraction/contracts/legal_structural_baseline_contract.md), [contracts/llm_proposition_extraction_contract.md](/home/admin2/chat_bot/specs/004-llm-legal-extraction/contracts/llm_proposition_extraction_contract.md), [contracts/legal_validation_contract.md](/home/admin2/chat_bot/specs/004-llm-legal-extraction/contracts/legal_validation_contract.md)

**Validation**: Code changes require automated tests. The first `004` slice also
requires a documented structural-baseline walkthrough, a notebook-first
semantic walkthrough, and a bounded managed-contour smoke validation path.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel
- **[Story]**: User story label (`[US1]`, `[US2]`, `[US3]`)
- Every task includes an exact file path

## Phase 1: Setup (Shared Context)

**Purpose**: Confirm the `004` execution surface, validation scope, and runtime policy

- [ ] T001 Capture the synchronized `004` structural-baseline scope and runtime-contour policy in `/home/admin2/chat_bot/specs/004-llm-legal-extraction/plan.md`
- [ ] T002 Record notebook-first versus managed-smoke execution expectations in `/home/admin2/chat_bot/specs/004-llm-legal-extraction/quickstart.md`
- [ ] T003 [P] Capture the `004` research decisions and deferred optimization boundaries in `/home/admin2/chat_bot/specs/004-llm-legal-extraction/research.md`

---

## Phase 2: Foundations (Blocking Prerequisites)

**Purpose**: Add shared schema, parsing, configuration, and validation primitives required by all stories

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T004 Align `004` runtime-contour settings, managed-smoke limits, and temporal defaults in `/home/admin2/chat_bot/src/app/settings.py`
- [ ] T005 Extend structural-legal schema support for `LegalAct`, `LegalSection`, `LegalFragment`, `LegalReference`, `PropositionCandidate`, `PropositionSupport`, `ExtractionRun`, `ValidationCaseSet`, `ValidationCase`, and `ValidationResult` in `/home/admin2/chat_bot/src/graph/schema.py`
- [ ] T006 [P] Add `004` type definitions and repository primitives for structural legal nodes, typed legal edges, and extraction runs in `/home/admin2/chat_bot/src/graph/types.py` and `/home/admin2/chat_bot/src/graph/repositories.py`
- [ ] T007 [P] Implement explicit legal citation normalization and parsing primitives in `/home/admin2/chat_bot/src/ingestion/legal_reference_parser.py`
- [ ] T008 [P] Implement structural lookup and bounded traversal helpers in `/home/admin2/chat_bot/src/retrieval/legal_reference_resolver.py` and `/home/admin2/chat_bot/src/retrieval/legal_traversal.py`
- [ ] T009 Implement fixed `004` validation-set loading support in `/home/admin2/chat_bot/src/evaluation/load_cases.py`
- [ ] T010 [P] Create the first fixed `004` validation fixture in `/home/admin2/chat_bot/tests/fixtures/legal_extraction_validation_cases.json`
- [ ] T011 [P] Add unit coverage for `004` settings, schema bootstrap, citation parsing, and traversal policy in `/home/admin2/chat_bot/tests/unit/test_settings.py`, `/home/admin2/chat_bot/tests/unit/test_graph_schema.py`, `/home/admin2/chat_bot/tests/unit/test_legal_reference_parser.py`, and `/home/admin2/chat_bot/tests/unit/test_legal_traversal_policy.py`
- [ ] T012 [P] Add contract coverage for the structural baseline and validation contracts in `/home/admin2/chat_bot/tests/contract/test_legal_structural_baseline_contract.py` and `/home/admin2/chat_bot/tests/contract/test_legal_validation_contract.py`
- [ ] T013 [P] Add integration coverage for `004` schema initialization and validation fixture loading in `/home/admin2/chat_bot/tests/integration/test_legal_validation_bootstrap.py`

**Checkpoint**: Shared schema, parsing, settings, and validation primitives are ready for story work

---

## Phase 3: User Story 1 - Build a structural legal baseline that can resolve and traverse explicit legal references (Priority: P1) 🎯 MVP

**Goal**: Build the version-aware legal graph baseline with exact reference resolution, typed legal edges, and bounded traversal

**Independent Test**: Load the bounded legal corpus and confirm that exact references such as `§ 4 AufenthG` resolve correctly, explicit citations become typed legal edges, and shallow traversal returns the expected directly connected legal context

### Validation for User Story 1

- [ ] T014 [P] [US1] Add integration coverage for exact legal reference resolution and current-version lookup in `/home/admin2/chat_bot/tests/integration/test_legal_structural_baseline.py`
- [ ] T015 [P] [US1] Add integration coverage for typed legal edge creation and bounded traversal in `/home/admin2/chat_bot/tests/integration/test_legal_traversal_flow.py`
- [ ] T016 [P] [US1] Add evaluation coverage for structural-baseline validation mode in `/home/admin2/chat_bot/tests/integration/test_legal_validation_cycle.py`

### Implementation for User Story 1

- [ ] T017 [P] [US1] Implement structural legal node persistence and hierarchy loading in `/home/admin2/chat_bot/src/ingestion/legal_structure_builder.py`
- [ ] T018 [P] [US1] Extend legal XML preview normalization with version-aware act and section mapping in `/home/admin2/chat_bot/src/ingestion/legal_xml_import.py`
- [ ] T019 [US1] Implement `LegalReference` extraction and persistence from section text in `/home/admin2/chat_bot/src/ingestion/legal_structure_builder.py` and `/home/admin2/chat_bot/src/graph/repositories.py`
- [ ] T020 [US1] Implement typed legal edge materialization for `CITES`, `DEFINES`, `EXCEPTION_TO`, `AMENDS`, and `SUPERSEDED_BY` in `/home/admin2/chat_bot/src/ingestion/legal_structure_builder.py`
- [ ] T021 [US1] Implement exact-reference resolution with current and `as_of` lookup support in `/home/admin2/chat_bot/src/retrieval/legal_reference_resolver.py`
- [ ] T022 [US1] Implement bounded traversal policy and structural context expansion in `/home/admin2/chat_bot/src/retrieval/legal_traversal.py` and `/home/admin2/chat_bot/src/retrieval/subgraph_builder.py`
- [ ] T023 [US1] Integrate structural legal lookup into answer orchestration in `/home/admin2/chat_bot/src/orchestration/answer_service.py`
- [ ] T024 [US1] Add structural-baseline execution and reporting entrypoints in `/home/admin2/chat_bot/src/evaluation/run_benchmark.py` and `/home/admin2/chat_bot/src/bot/main.py`
- [ ] T025 [US1] Document the structural-baseline walkthrough and exact-reference checks in `/home/admin2/chat_bot/specs/004-llm-legal-extraction/quickstart.md`

**Checkpoint**: The structural legal baseline resolves explicit legal references and returns bounded typed context without LLM inference

---

## Phase 4: User Story 2 - Extract grounded legal propositions with a real LLM on top of the structural baseline (Priority: P2)

**Goal**: Run real LLM-backed proposition extraction on the bounded legal corpus and persist reviewable, source-grounded semantic candidates

**Independent Test**: Process the legal corpus through the extractor and confirm that grounded proposition candidates are created with supporting source fragments, structural parents, run metadata, and no automatic trusted promotion

### Validation for User Story 2

- [ ] T026 [P] [US2] Add contract coverage for the proposition extraction output contract in `/home/admin2/chat_bot/tests/contract/test_legal_proposition_extraction_contract.py`
- [ ] T027 [P] [US2] Add integration coverage for grounded proposition candidate persistence in `/home/admin2/chat_bot/tests/integration/test_legal_proposition_extraction.py`
- [ ] T028 [P] [US2] Add integration coverage for invalid output rejection, weak-grounding flagging, and ambiguous-output isolation in `/home/admin2/chat_bot/tests/integration/test_legal_extraction_review_boundary.py`

### Implementation for User Story 2

- [ ] T029 [P] [US2] Implement proposition candidate and support persistence adapters in `/home/admin2/chat_bot/src/review/claim_repository.py`
- [ ] T030 [P] [US2] Implement the minimum prompt contract and structured response parser in `/home/admin2/chat_bot/src/ingestion/legal_proposition_extractor.py`
- [ ] T031 [US2] Implement LLM-backed extraction orchestration over legal fragments in `/home/admin2/chat_bot/src/ingestion/legal_extraction_service.py`
- [ ] T032 [US2] Implement invalid-output rejection, weak-grounding flagging, ambiguous-output isolation, and semantic run-status capture in `/home/admin2/chat_bot/src/ingestion/legal_extraction_service.py`
- [ ] T033 [US2] Integrate pending review-task creation for proposition candidates in `/home/admin2/chat_bot/src/review/review_task_repository.py` and `/home/admin2/chat_bot/src/review/review_service.py`
- [ ] T034 [US2] Enforce untrusted-by-default semantic candidates in `/home/admin2/chat_bot/src/retrieval/trust_filter.py` and `/home/admin2/chat_bot/src/orchestration/answer_service.py`
- [ ] T035 [US2] Add semantic-enriched evaluation mode and result recording in `/home/admin2/chat_bot/src/evaluation/run_benchmark.py` and `/home/admin2/chat_bot/src/evaluation/load_cases.py`
- [ ] T036 [US2] Document the semantic extraction walkthrough and reviewer grounding expectations in `/home/admin2/chat_bot/specs/004-llm-legal-extraction/quickstart.md`

**Checkpoint**: The legal corpus produces reviewable proposition candidates grounded in fragments and structural legal parents

---

## Phase 5: User Story 3 - Run the same extraction contract across operator-managed and managed contours (Priority: P3)

**Goal**: Execute the same extraction contract through the notebook-first operator contour and a bounded managed-API smoke contour with auditable metadata and resume safety

**Independent Test**: Run the full bounded corpus through the operator-managed notebook contour, then run a bounded managed-contour smoke pass and confirm one schema, one provenance model, contour-specific metadata, and no requirement for full-corpus paid inference

### Validation for User Story 3

- [ ] T037 [P] [US3] Add contract coverage for runtime-contour metadata and managed-smoke compatibility in `/home/admin2/chat_bot/tests/contract/test_legal_runtime_contour_contract.py`
- [ ] T038 [P] [US3] Add integration coverage for operator-managed notebook execution and resume handling in `/home/admin2/chat_bot/tests/integration/test_legal_notebook_runtime.py`
- [ ] T039 [P] [US3] Add integration coverage for bounded managed-contour smoke validation in `/home/admin2/chat_bot/tests/integration/test_legal_managed_smoke.py`

### Implementation for User Story 3

- [ ] T040 [P] [US3] Add `004` runtime-contour settings and managed-smoke limits in `/home/admin2/chat_bot/src/app/settings.py`
- [ ] T041 [P] [US3] Implement contour-aware run planning and backend selection in `/home/admin2/chat_bot/src/ingestion/legal_extraction_service.py`
- [ ] T042 [US3] Implement notebook-first execution helpers and resume-safe run state in `/home/admin2/chat_bot/src/ingestion/reindex_state.py` and `/home/admin2/chat_bot/src/ingestion/reindex_state_store.py`
- [ ] T043 [US3] Implement the bounded managed-API smoke path using the fixed `004` validation fixture or an explicitly bounded subset in `/home/admin2/chat_bot/src/evaluation/run_benchmark.py`
- [ ] T044 [US3] Persist effective contour, backend, and model metadata for notebook and managed runs in `/home/admin2/chat_bot/src/ingestion/legal_extraction_service.py` and `/home/admin2/chat_bot/src/graph/repositories.py`
- [ ] T045 [US3] Document Colab or Kaggle full-eval execution versus managed-API smoke validation in `/home/admin2/chat_bot/specs/004-llm-legal-extraction/quickstart.md` and `/home/admin2/chat_bot/AGENTS.md`

**Checkpoint**: The same extraction contract runs through notebook and managed contours with bounded paid-token use and explicit runtime metadata

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Finish operator guidance, walkthrough validation, and cross-file sync for the first `004` slice

- [ ] T046 [P] Refresh `004` runtime-contour and notebook-first guidance in `/home/admin2/chat_bot/AGENTS.md`
- [ ] T047 [P] Refresh notebook-versus-managed operational notes in `/home/admin2/chat_bot/operations_checklist.md` and `/home/admin2/chat_bot/jina_embeddings_playbook.md`
- [ ] T048 [P] Add the first `004` validation fixture walkthrough notes to `/home/admin2/chat_bot/specs/004-llm-legal-extraction/quickstart.md`
- [ ] T049 Run the `004` structural-baseline walkthrough, notebook semantic walkthrough, and bounded managed-smoke walkthrough, then update `/home/admin2/chat_bot/specs/004-llm-legal-extraction/quickstart.md`
- [ ] T050 Mark completed implementation tasks and capture follow-up items in `/home/admin2/chat_bot/specs/004-llm-legal-extraction/tasks.md`
- [ ] T051 [P] Add regression coverage preserving the `003` embedding contract and local-only graph-write rule in `/home/admin2/chat_bot/tests/integration/test_legal_embedding_contract_regression.py`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1: Setup**: no dependencies
- **Phase 2: Foundations**: depends on Phase 1 and blocks all user stories
- **Phase 3: US1**: depends on Phase 2 and is the recommended MVP slice
- **Phase 4: US2**: depends on Phase 2 and builds directly on US1 structural baseline
- **Phase 5: US3**: depends on Phase 2 and US2 runtime orchestration, and benefits from US1 structural execution paths
- **Phase 6: Polish**: depends on all desired stories

### User Story Dependencies

- **US1 (P1)**: starts after Foundations; no dependency on other stories
- **US2 (P2)**: depends on US1 because semantic extraction is defined on top of the structural legal baseline
- **US3 (P3)**: depends on US2 extraction orchestration and reuses US1 structural and validation paths

### Within Each User Story

- Validation tasks should be written before or alongside implementation tasks
- Shared structural graph primitives must exist before story-specific orchestration
- The structural legal baseline must exist before semantic extraction is measured
- The operator-managed notebook path should be working before managed-smoke comparison is added
- The fixed validation fixture must exist before walkthrough and comparison tasks

### Parallel Opportunities

- `T005`, `T006`, `T007`, `T008`, `T010`, `T011`, `T012`, and `T013` can run in parallel during Foundations
- `T014`, `T015`, and `T016` can run in parallel for US1 validation
- `T017`, `T018`, and `T021` can run in parallel before US1 orchestration converges on `T019`-`T024`
- `T026`, `T027`, and `T028` can run in parallel for US2 validation
- `T029` and `T030` can run in parallel before US2 orchestration converges on `T031`-`T035`
- `T037`, `T038`, and `T039` can run in parallel for US3 validation
- `T040` and `T041` can run in parallel before US3 contour wiring converges on `T042`-`T045`
- `T046`, `T047`, and `T048` can run in parallel in the Polish phase

---

## Parallel Example: User Story 1

```bash
# Validation in parallel
Task: "Add integration coverage for exact legal reference resolution and current-version lookup in tests/integration/test_legal_structural_baseline.py"
Task: "Add integration coverage for typed legal edge creation and bounded traversal in tests/integration/test_legal_traversal_flow.py"
Task: "Add evaluation coverage for structural-baseline validation mode in tests/integration/test_legal_validation_cycle.py"

# Independent implementation in parallel
Task: "Implement structural legal node persistence and hierarchy loading in src/ingestion/legal_structure_builder.py"
Task: "Extend legal XML preview normalization with version-aware act and section mapping in src/ingestion/legal_xml_import.py"
Task: "Implement exact-reference resolution with current and as_of lookup support in src/retrieval/legal_reference_resolver.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundations
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Confirm exact legal references resolve and structural traversal behaves under the typed policy
5. Demo the structural legal baseline before adding semantic extraction

### Incremental Delivery

1. Complete Setup + Foundations
2. Add US1 and validate the structural legal baseline
3. Add US2 and validate grounded proposition extraction plus review boundaries
4. Add US3 and validate notebook-first full runs plus managed-smoke compatibility
5. Finish with operator guidance, walkthroughs, and cross-file sync

### Parallel Team Strategy

1. One engineer completes Foundations
2. Then split work:
   - Engineer A: US1 structural legal graph and traversal
   - Engineer B: US2 proposition extraction and review boundary
   - Engineer C: US3 runtime contour and managed-smoke compatibility after US2 orchestration is stable
3. Finish with shared walkthrough validation and documentation sync

---

## Notes

- `[P]` means different files and no dependency on unfinished tasks
- `[US1]`, `[US2]`, and `[US3]` map directly to the feature spec
- The first `004` comparison point is the structural legal baseline, not the raw `003` scaffold alone
- The first `004` runtime path is notebook-first for full-corpus evaluation
- Managed paid APIs remain in scope, but only as bounded smoke validation until full paid runs are justified
- The first `004` validation fixture should cover direct section cites, amendment/version links, and exception/condition references
- Keep the `003` embedding contract unchanged while replacing the semantic extraction layer

---

description: "Task list template for feature implementation"
---

# Tasks: [FEATURE NAME]

**Input**: Design documents from `/specs/[###-feature-name]/`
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

<!-- 
  ============================================================================
  IMPORTANT: The tasks below are SAMPLE TASKS for illustration purposes only.
  
  The /speckit.tasks command MUST replace these with actual tasks based on:
  - User stories from spec.md (with their priorities P1, P2, P3...)
  - Feature requirements from plan.md
  - Entities from data-model.md
  - Endpoints from contracts/
  
  Tasks MUST be organized by user story so each story can be:
  - Implemented independently
  - Tested independently
  - Delivered as an MVP increment
  
  DO NOT keep these sample tasks in the generated tasks.md file.
  ============================================================================
-->

## Phase 1: Setup (Shared Context)

**Purpose**: Establish scope, affected files, and validation approach

- [ ] T001 Identify affected artifacts and confirm target paths from plan.md
- [ ] T002 Capture source materials, assumptions, and open questions for this work
- [ ] T003 [P] Define validation steps for each artifact type touched

---

## Phase 2: Foundations (Blocking Prerequisites)

**Purpose**: Shared prerequisites that MUST be complete before story-specific work

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

Examples of foundational tasks (adjust based on your project):

- [ ] T004 Align terminology and scope across spec.md, plan.md, and existing docs
- [ ] T005 [P] Prepare target files/directories needed for this workstream
- [ ] T006 [P] Record any required freshness dates or source traceability notes
- [ ] T007 Create shared structure, schema, or document sections all stories depend on
- [ ] T008 Define review checklist for constitution compliance
- [ ] T009 Setup environment/configuration only if implementation work is included

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - [Title] (Priority: P1) 🎯 MVP

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Validation for User Story 1 ⚠️

> **NOTE:** Validation tasks are mandatory. Automated tests are mandatory when
> code behavior changes.

- [ ] T010 [P] [US1] Cross-document consistency check for affected files
- [ ] T011 [P] [US1] Automated or manual validation for the main user journey

### Implementation for User Story 1

- [ ] T012 [P] [US1] Update primary artifact in [exact file path]
- [ ] T013 [P] [US1] Update supporting artifact in [exact file path]
- [ ] T014 [US1] Implement shared logic or content changes in [exact file path]
- [ ] T015 [US1] Add or update dependent feature/document in [exact file path]
- [ ] T016 [US1] Record assumptions, caveats, and traceability notes
- [ ] T017 [US1] Sync related guidance or references affected by user story 1

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - [Title] (Priority: P2)

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Validation for User Story 2 ⚠️

- [ ] T018 [P] [US2] Cross-document consistency check for affected files
- [ ] T019 [P] [US2] Automated or manual validation for the main user journey

### Implementation for User Story 2

- [ ] T020 [P] [US2] Update primary artifact in [exact file path]
- [ ] T021 [US2] Implement supporting change in [exact file path]
- [ ] T022 [US2] Add validation notes, examples, or tests in [exact file path]
- [ ] T023 [US2] Sync with User Story 1 outputs if needed

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - [Title] (Priority: P3)

**Goal**: [Brief description of what this story delivers]

**Independent Test**: [How to verify this story works on its own]

### Validation for User Story 3 ⚠️

- [ ] T024 [P] [US3] Cross-document consistency check for affected files
- [ ] T025 [P] [US3] Automated or manual validation for the main user journey

### Implementation for User Story 3

- [ ] T026 [P] [US3] Update primary artifact in [exact file path]
- [ ] T027 [US3] Implement supporting change in [exact file path]
- [ ] T028 [US3] Add validation notes, examples, or tests in [exact file path]

**Checkpoint**: All user stories should now be independently functional

---

[Add more user story phases as needed, following the same pattern]

---

## Phase N: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] TXXX [P] Cross-reference updates in affected docs/specs/templates
- [ ] TXXX Cleanup and simplify wording, structure, or implementation
- [ ] TXXX Refresh stale dates, citations, or evidence notes
- [ ] TXXX [P] Add follow-up tests/checks in tests/ or review notes if requested
- [ ] TXXX Run quickstart.md or equivalent walkthrough validation

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - May integrate with US1/US2 but should be independently testable

### Within Each User Story

- Validation tasks must be defined before implementation tasks
- Shared artifacts before dependent artifacts
- Core implementation/content before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- All validation tasks for a user story marked [P] can run in parallel
- Independent artifact updates within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 1

```bash
# Launch validation for User Story 1 together:
Task: "Cross-document consistency check for affected files"
Task: "Automated or manual validation for the main user journey"

# Launch independent artifact updates for User Story 1 together:
Task: "Update primary artifact in [exact file path]"
Task: "Update supporting artifact in [exact file path]"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Validation must match artifact type; code changes require tests
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence

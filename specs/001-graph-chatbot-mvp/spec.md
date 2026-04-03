# Feature Specification: Multilingual graph chatbot MVP

**Feature Branch**: `001-graph-chatbot-mvp`  
**Created**: 2026-03-21  
**Status**: Draft  
**Input**: User description: "Create a multilingual Telegram chatbot that uses graph-first RAG over legal and bureaucratic knowledge, preserves source provenance, supports per-user memory, and routes messy user questions to grounded answers with citations and reviewable knowledge states."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Get a grounded answer in chat (Priority: P1)

A group member asks a legal or bureaucratic question in everyday language and
receives a grounded answer that reflects the user's situation, explains the next
action, and cites the supporting source material.

**Why this priority**: This is the core product value. If the bot cannot answer
real questions with grounded support, the rest of the system has little value.

**Independent Test**: Can be fully tested by asking representative questions in
the target chat context and verifying that the bot returns a relevant answer,
source-backed explanation, and actionable next steps.

**Acceptance Scenarios**:

1. **Given** a user asks a question about eligibility, procedure, or required
   action, **When** the bot recognizes enough context to answer, **Then** it
   returns a concise response with supporting citations and a clear recommended
   next step.
2. **Given** a user asks a vague or colloquial question, **When** the system maps
   it to the relevant legal or procedural topic, **Then** the answer reflects the
   intended topic rather than only keyword matches.
3. **Given** a question depends on linked facts such as status, authority, and
   benefit, **When** the bot prepares its answer, **Then** the response is based
   on the connected knowledge path and not on an isolated text fragment.
4. **Given** the retrieved evidence is insufficient or conflicting, **When** the
   bot cannot safely produce a grounded answer, **Then** it asks a clarifying
   question or explicitly states the uncertainty instead of presenting a confident
   unsupported conclusion.
5. **Given** a user asks in one language while the most relevant evidence exists
   in another, **When** the system retrieves supporting knowledge, **Then** it can
   still ground the answer in that cross-language evidence.

---

### User Story 2 - Maintain safe user memory and chat continuity (Priority: P2)

A returning user receives more relevant answers because the bot can use retained
context about prior questions and preferences, while the user can also reduce or
delete that memory when needed.

**Why this priority**: Continuity improves usability in repeated support
conversations, but it must remain controllable and bounded.

**Independent Test**: Can be tested by interacting as the same user across
multiple sessions, confirming that retained context improves follow-up answers,
and then verifying that memory reduction or deletion changes subsequent behavior.

**Acceptance Scenarios**:

1. **Given** a returning user asks a follow-up question, **When** relevant prior
   context exists, **Then** the bot uses that context to avoid unnecessary
   repetition and tailor the answer.
2. **Given** a user requests memory reduction, **When** the request is completed,
   **Then** the bot keeps only condensed context needed for continuity.
3. **Given** a user requests memory deletion, **When** the request is completed,
   **Then** the bot stops using prior retained context for that user.
4. **Given** a user loses access to the target group, **When** that membership
   change is detected, **Then** the bot removes the user's retained group-related
   memory.

---

### User Story 3 - Review and promote trustworthy knowledge (Priority: P3)

A moderator or domain reviewer inspects newly extracted community knowledge,
decides whether it is trustworthy, and controls whether it can influence future
answers.

**Why this priority**: The product works in a sensitive domain where unreviewed
community knowledge can be helpful but cannot be treated as trusted by default.

**Independent Test**: Can be tested by importing candidate knowledge from chat or
other sources, reviewing it, and verifying that only approved items influence
future user answers as trusted support.

**Acceptance Scenarios**:

1. **Given** the system extracts a candidate claim from chat or other source
   material, **When** it enters the knowledge base, **Then** it is marked as
   reviewable and not treated as trusted guidance by default.
2. **Given** a reviewer approves a candidate claim, **When** the approval is
   recorded, **Then** future answers may cite or rely on that claim as verified
   support.
3. **Given** a reviewer rejects or deprecates a candidate claim, **When** the
   status changes, **Then** future answers do not rely on it as current trusted
   guidance.

### Edge Cases

- What happens when a user mixes multiple languages in one question or uses slang
  that does not resemble source wording?
- What happens when the question contains typos, OCR-like noise, transliteration,
  or mixed alphabets that partially distort key terms?
- How does the system respond when the same topic has a formal legal rule and a
  conflicting community practice note?
- What happens when a source is outdated, partially applicable, or missing key
  contextual qualifiers?
- How does the system behave when the user asks outside the supported domain or
  without enough facts to determine eligibility or procedure?
- What happens when multiple users in the same conversation create overlapping
  context that must not leak between them?

### Grounding and truth boundary

The system treats retrieved and cited source material as the truth boundary.
LLM outputs are allowed to vary across runs and providers as long as they remain
grounded in the available source text, preserve provenance, and pass the
applicable review or trust-state checks. Embedding backends are held to a
stricter standard: they may vary operationally, but only if they remain
compatible with the validated retrieval contract.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST accept user questions in the target chat environment
  and produce answers in the same conversational channel.
- **FR-002**: The system MUST support user questions written in Ukrainian,
  Russian, German, and mixed-language variants common in the target community.
- **FR-003**: The system MUST retrieve and use connected knowledge about legal
  rules, procedures, authorities, requirements, and benefits when forming answers.
- **FR-003a**: The system MUST support retrieval when the user's question and the
  best supporting knowledge are written in different supported languages.
- **FR-004**: The system MUST provide source-backed citations or references for
  substantive legal or procedural claims presented to the user.
- **FR-005**: The system MUST ask for clarification or state uncertainty when the
  available evidence is insufficient, contradictory, or too weak for a grounded
  answer.
- **FR-006**: The system MUST retain per-user conversational memory that can be
  used to improve follow-up interactions within allowed scope.
- **FR-007**: Users MUST be able to request memory reduction and full memory
  deletion for their retained conversational context.
- **FR-008**: The system MUST remove retained group-related memory when a user no
  longer belongs to the supported group context.
- **FR-009**: The system MUST preserve provenance for knowledge items so reviewers
  can trace claims back to their source material and freshness context.
- **FR-010**: The system MUST separate trusted knowledge from newly extracted or
  unverified claims and treat those states differently during answer generation.
- **FR-011**: Reviewers MUST be able to approve, reject, or deprecate candidate
  knowledge items before they are treated as trusted support.
- **FR-012**: The system MUST support knowledge ingestion from curated documents
  and exported community discussions in the MVP scope.
- **FR-013**: The system MUST map colloquial or ambiguous user phrasing to the
  appropriate domain topic, procedure, or rule when sufficient evidence exists.
- **FR-013a**: The system MUST remain useful when relevant inputs contain common
  noise such as typos, lightly corrupted text, or inconsistent terminology from
  imported community materials.
- **FR-014**: The system MUST avoid leaking one user's retained context into
  another user's conversation.
- **FR-015**: The system MUST present the user with a concise actionable outcome,
  such as what to do next, which authority matters, or what condition changes the
  answer, rather than only returning source excerpts.

### Key Entities *(include if feature involves data)*

- **User Profile**: A participant who asks questions, has scoped conversational
  memory, and may gain or lose access to the supported group context.
- **User Query**: A natural-language question or follow-up that may be ambiguous,
  multilingual, or colloquial, and that must be mapped to the relevant topic.
- **Knowledge Source**: A document, chat excerpt, or approved external source that
  supplies evidence, provenance, freshness context, and support for claims.
- **Rule or Procedure**: A structured statement about eligibility, obligations,
  required actions, exceptions, or next steps.
- **Authority**: An organization or office that administers a procedure, benefit,
  or legal process relevant to the answer.
- **Benefit or Outcome**: A support entitlement, procedural result, or practical
  outcome that may apply to the user.
- **Observation or Claim**: A candidate knowledge item derived from community
  discussion or extraction that requires review before trusted use.
- **Review Decision**: A reviewer action that marks a claim as approved, rejected,
  deprecated, or otherwise not ready for trusted use.

## Assumptions & Open Questions *(mandatory)*

### Assumptions

- **A-001**: The first release is primarily intended for a defined group context
  rather than an unrestricted public audience, which keeps moderation and memory
  scope manageable.
- **A-002**: Users value grounded, actionable guidance more than long-form legal
  explanation, so concise answers with supporting references are the default.
- **A-003**: Community-derived knowledge can improve answer quality, but only when
  it remains clearly separated from trusted reviewed knowledge.
- **A-004**: Retrieval quality will improve over time, but the user-facing promise
  in the MVP remains stable: grounded multilingual answers, citations, and safe
  handling of uncertainty.
- **A-005**: Approved external informational sources are intentionally deferred to
  a later version and are not part of the `001` MVP ingestion scope.

### Open Questions

- **Q-002**: The operational review workflow for moderators is still open, even
  though the need for reviewable knowledge states is already clear.
- **Q-003**: The final policy for how long user memory should persist after
  inactivity has not yet been formalized.

## MVP Scope Boundary *(mandatory)*

- The `001` MVP targets refugee-focused legal and bureaucratic assistance in
  Germany for one primary chat community.
- The `001` MVP is limited to high-frequency questions about benefits,
  procedures, responsible authorities, eligibility conditions, and required
  documents.
- The `001` MVP includes curated documents and exported community discussions as
  ingestion sources.
- The `001` MVP excludes broad general-purpose legal research, free-form civic
  advice outside anchored procedures or benefits, medical guidance, and approved
  external informational source ingestion.

## Evidence & References *(mandatory for research-backed or time-sensitive work)*

- **Source**: [external_research.md](/home/admin2/chat_bot/external_research.md)
  **Relevance**: Consolidated product and architecture direction covering graph
  knowledge, provenance, validation, and staged RAG evolution in this domain.
  **Date/Freshness**: 2026-03-20
  **Notes**: Serves as the highest-level research summary of the intended product.

- **Source**: [external_research.md](/home/admin2/chat_bot/external_research.md)
  **Relevance**: Defines ontology-centric reasoning, human-in-the-loop validation,
  provenance requirements, temporal handling, and the distinction between trusted
  graph knowledge and transactional data.
  **Date/Freshness**: 2026-03-20
  **Notes**: Supports reviewable knowledge states and graph-grounded legal support.

- **Source**: [research_multihop_reasoning.md](/home/admin2/chat_bot/research_multihop_reasoning.md)
  **Relevance**: Supports the need for connected reasoning, provenance tracking,
  canonicalization, and graph-supported multi-hop answers over text-heavy domains.
  **Date/Freshness**: 2026-03-20
  **Notes**: Informs the requirement that answers use linked facts rather than
  isolated text retrieval alone.

- **Source**: [operations_checklist.md](/home/admin2/chat_bot/operations_checklist.md)
  **Relevance**: Captures the distilled operational assumptions that now govern
  runtime setup, embedding checks, and graph validation for the MVP.
  **Date/Freshness**: 2026-03-25
  **Notes**: Used as the concise operational summary after exploratory notes were archived.

- **Source**: [external_research_raw.md](/home/admin2/chat_bot/external_research_raw.md)
  **Relevance**: Preserved raw research transcript backing the cleaned external
  summary and traceability requirements.
  **Date/Freshness**: 2026-03-20
  **Notes**: Included as provenance support rather than direct feature language.

- **Source**: [jina_embeddings_playbook.md](/home/admin2/chat_bot/jina_embeddings_playbook.md)
  **Relevance**: Captures the final embedding decision, multilingual retrieval
  contract, allowed local variants, and the operational split between hosted and
  local runtime paths.
  **Date/Freshness**: 2026-03-25
  **Notes**: Replaces earlier exploratory embedding notes as the canonical reference.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In a representative set of at least 30 evaluation questions, at
  least 80% of answers provide a relevant next step and supporting reference that
  reviewers judge as grounded in the available knowledge.
- **SC-002**: At least 75% of vague or colloquial test questions are mapped to the
  intended topic or procedure without requiring manual reformulation by the user.
- **SC-002a**: In a multilingual evaluation set, at least 70% of questions retrieve
  grounded support even when the most relevant supporting source is written in a
  different supported language than the query.
- **SC-003**: At least 90% of follow-up questions from returning users can be
  answered without the user having to restate previously supplied relevant context.
- **SC-004**: After a user requests memory deletion, no previously retained
  personal conversation context appears in that user's next validation interaction.

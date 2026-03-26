# Research: Multilingual graph chatbot MVP

## Decision 1: Use a graph-first hybrid retrieval architecture

**Decision**: Use Neo4j as the canonical knowledge and retrieval context store,
with vector retrieval as the entry point and graph traversal as the grounding
expansion step before answer synthesis.

**Rationale**: The domain depends on connected reasoning across legal norms,
requirements, authorities, benefits, procedures, and exceptions. The root research
shows that pure vector retrieval misses linked context, while graph expansion over
retrieved anchors supports multi-hop reasoning and better explainability.

**Alternatives considered**:
- Pure vector RAG over chunked documents: simpler to ship, but weaker on linked
  exceptions and authority/procedure chains.
- SQL-only structured modeling: workable for narrow workflows, but poor fit for
  flexible domain linking and evolving ontology.
- Full GraphRAG framework adoption from day one: powerful, but too heavy for the
  first production slice.

## Decision 2: Split Neo4j and PostgreSQL by data ownership

**Decision**: Store canonical knowledge, query anchors, provenance links, and
reviewable claims in Neo4j; store users, sessions, Telegram membership state,
memory metadata, review assignments, and operational logs in PostgreSQL.

**Rationale**: This preserves the constitution's requirement for architectural
separation. Neo4j is strongest for relationship-heavy retrieval and provenance
navigation, while PostgreSQL is better for transactional correctness, audit tables,
and operational lifecycle data.

**Alternatives considered**:
- Store everything in Neo4j: simpler at first, but weak for transactional integrity
  and admin operations.
- Store everything in PostgreSQL plus vectors: feasible, but degrades graph-native
  reasoning and provenance traversal.

## Decision 3: Start with pragmatic multilingual embeddings, not generative embeddings

**Decision**: Use `jina-embeddings-v5-text-small-retrieval-GGUF` as the first production embedding target
for the MVP, and postpone experiments with advanced generative embeddings until
after the baseline retrieval and evaluation loop is stable.

**Rationale**: The final Jina playbook converges on the same practical point:
the MVP needs strong multilingual semantic alignment, not built-in hybrid lexical
retrieval. The retrieval-tuned GGUF variant is a better fit for the current
graph-first strategy because it stays focused on dense semantic search, supports
query/document asymmetry, and is better aligned with low-footprint local
deployment.

**Operational contract**: The embedding layer MUST use explicit retrieval prefixes:
`Query: ` for user search inputs and `Document: ` for indexed knowledge text. This
keeps the asymmetric retrieval behavior stable across local runtime and fallback
test modes.
The embedding layer MUST keep vectors normalized.
Vector dimensionality MUST remain parameterized by configuration, with `1024` as
the current default for the selected Jina retrieval model.
For production deployment, the Jina GGUF runtime SHOULD be hosted as a dedicated
embedding service rather than inside the Telegram bot worker process.
`XXS` variants are disallowed for this project because the local comparison
artifacts show materially worse vector agreement than `Q8` and `F16`.

**Alternatives considered**:
- Start with advanced generative embeddings: potentially stronger reasoning
  alignment, but higher operational complexity and weaker MVP velocity.
- Use `BAAI/bge-m3`: strong and versatile, but its hybrid-search feature set is
  not required for the `001` MVP and would add unnecessary complexity to the
  baseline retrieval path.
- Use monolingual embeddings per language: simpler evaluation per language, but
  worse cross-language retrieval and more pipeline fragmentation.
- Store the full embedding metadata pack on every node: possible, but excessive
  for `001`. A separate `EmbeddingProfile` plus `embedding_profile_id` on nodes
  is simpler and keeps reindex migrations manageable.

## Decision 4: Preserve raw artifacts and separate trusted from unverified knowledge

**Decision**: Keep raw imported documents and chat exports outside canonical
knowledge nodes, create extracted claims as reviewable items with provenance, and
only treat approved claims as trusted support for answers.

**Rationale**: The domain is legally sensitive. Research consistently points to
provenance, temporal validity, and human validation as non-negotiable controls.
This also prevents community noise from silently overwriting normative sources.

**Alternatives considered**:
- Write extracted chat findings directly into canonical knowledge: faster, but
  unsafe and hard to audit.
- Ignore community knowledge in the MVP: safer, but misses a major practical value
  source and delays the review loop architecture.

## Decision 5: Model user questions as first-class entities

**Decision**: Persist normalized user queries and their resolved topic mappings as
first-class entities linked to rules, procedures, and answer patterns.

**Rationale**: The root research emphasizes that real chat value comes from mapping
messy user language to formal procedures and rules. Capturing those mappings gives
the system a durable bridge between colloquial phrasing and structured knowledge.

**Alternatives considered**:
- Keep query interpretation purely ephemeral: easier to build, but loses a core
  compounding knowledge loop.
- Store only chat history text without normalized query entities: useful for memory,
  but weaker for reusable retrieval improvement.

## Decision 6: Use staged retrieval improvements with evaluation gates

**Decision**: Deliver retrieval in stages: semantic baseline, hybrid reranking and
graph expansion, then noisy-text and cross-language improvements, each gated by
evaluation results.

**Rationale**: The project should ship a working end-to-end answer loop first.
The final root research summaries and Jina playbook all point toward iterative
improvement rather than front-loading every retrieval technique.

**Alternatives considered**:
- Build the full hybrid stack before any chatbot release: richer design, but slow
  path to a measurable MVP.
- Freeze the baseline indefinitely: faster initial release, but leaves obvious
  quality gains unexplored.

## Decision 7: Keep the LLM request queue co-located with the single runtime

**Decision**: For `001`, keep request prioritization and queueing inside the same
local service contour as the single LLM runtime. Do not introduce a separate LLM
dispatcher service yet.

**Rationale**: The current system has a single LLM backend. A separate dispatcher
would add process, deployment, and observability overhead without solving a real
scale problem yet. A co-located priority queue is enough to serialize access,
protect interactive Telegram latency, and defer background jobs until capacity is
available.

**Operational contract**: Interactive Telegram requests should have the highest
priority, internal GraphRAG work should be lower, and background tasks should be
lowest. The queue should remain local to the single runtime until the system adds
multiple runtimes, paid external capacity, or cross-machine batching needs.

**Alternatives considered**:
- Separate dispatcher service from day one: cleaner long-term separation, but too
  much operational overhead for one local runtime.
- No queue at all: simpler, but risks parallel contention and unstable response
  times under mixed workloads.

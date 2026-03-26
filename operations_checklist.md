# Operations Checklist

## Before Starting Work

1. Check whether Neo4j Aura Free is paused.
2. Check whether local `llama-server` is actually running.
3. Confirm whether `ENABLE_EMBEDDING_ROUTER` is enabled.
4. Confirm which embedding workflow is active:
   - interactive user-query failover
   - local-only graph writes
5. Confirm the local model alias if `llama-server` is used.
6. Confirm the active embedding profile:
   - model
   - variant
   - dimension
   - normalized or not
   - `Query: ` / `Document: ` contract

## Jina Embeddings

1. Use retrieval-specific Jina weights only.
2. Use:
   - `Query: ` for queries
   - `Document: ` for indexed text
3. Keep vectors normalized.
4. Keep dimension fixed per active index.
5. Current validated dimension: `1024`
6. Allowed local variants:
   - `Q8`
   - `F16`
7. Forbidden local variant:
   - `XXS`
8. Do not treat CPU as the main embedding backend.

## Local Llama-Server

1. Run in embeddings mode.
2. Keep `pooling=last`.
3. Keep `parallel=1` unless there is a very good reason to change it.
4. Start with `ctx-size=8192`.
5. Tune `batch-size` and `ubatch-size` before touching `ctx-size`.
6. If the server is not running, say so explicitly before any embedding work.
7. For the current dev setup, do not launch `llama-server` on this machine.
8. Treat `127.0.0.1:18080` as a reverse-SSH forwarded endpoint from another
   host.

## Neo4j

1. Neo4j is the graph DB and vector DB.
2. Keep one active embedding profile per retrieval path.
3. Keep vector indexes aligned with the active dimension.
4. Check index state before writing data.
5. Check node `embedding_size` after writes.
6. Do not mix dimensions or profile ids in one active retrieval path.

## Large Vector Writes

1. Do not assume MCP is safe for large embedding payloads.
2. For large vector writes, prefer:
   - official Neo4j driver
   - Aura HTTP `query/v2`
3. After writing, always read back:
   - `size(n.embedding_v1)`
   - `embedding_profile_id`

## If Something Breaks

1. First suspect a paused Aura instance.
2. Then check whether `llama-server` is down.
3. Then check whether interactive failover is behaving as configured.
4. Then check dimension mismatch.
5. Then check profile mismatch.
6. Then check whether someone accidentally changed prefixes or normalization.

## Canonical References

- [jina_embeddings_playbook.md](/home/admin2/chat_bot/jina_embeddings_playbook.md)
- [neo4j_playbook.md](/home/admin2/chat_bot/neo4j_playbook.md)

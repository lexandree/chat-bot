"""Chat message intake for the MVP."""

from __future__ import annotations

from orchestration.answer_service import synthesize_answer
from orchestration.memory_orchestrator import attach_memory_context
from retrieval.query_mapper import build_user_query_record
from retrieval.subgraph_builder import build_grounding_bundle
from retrieval.vector_search import search_vectors


def handle_chat_message(message: dict[str, object], services: dict[str, object]) -> dict[str, object]:
    query_record = build_user_query_record(str(message["text"]), language_tags=message.get("language_tags", []))
    services["user_query_repository"].upsert(query_record)
    search_results = search_vectors(services["neo4j_client"], services["embedder"], str(message["text"]))
    backend_metadata = dict(getattr(services["embedder"], "last_result_metadata", {}))
    if backend_metadata:
        query_record["embedding_backend_used"] = backend_metadata.get("backend_name", "unknown")
    bundle = build_grounding_bundle(query_record, search_results)
    if backend_metadata:
        bundle["embedding_backend"] = backend_metadata.get("backend_name")
        bundle["embedding_routing_mode"] = backend_metadata.get("routing_mode")
    user_id = str(message.get("user_id", "anonymous"))
    memory_repository = services.get("memory_repository")
    memory_entry = memory_repository.get(user_id) if memory_repository else None
    response = attach_memory_context(user_id, memory_entry, bundle)
    if backend_metadata:
        response["embedding_backend"] = backend_metadata.get("backend_name")
        response["embedding_routing_mode"] = backend_metadata.get("routing_mode")
    if memory_repository is not None:
        memory_repository.save(user_id, str(message["text"]))
    return response

"""Answer synthesis with explicit citations."""

from __future__ import annotations

from .clarification_service import build_clarification_response, needs_clarification
from retrieval.trust_filter import filter_trusted_claims


def synthesize_answer(grounding_bundle: dict[str, object]) -> dict[str, object]:
    if needs_clarification(grounding_bundle):
        return build_clarification_response()

    first = grounding_bundle["citations"][0]
    query = grounding_bundle["query"]["normalized_text"]
    trusted_claims = filter_trusted_claims(grounding_bundle.get("claims", []))
    memory = grounding_bundle.get("memory", "")
    context_type = grounding_bundle.get("context_type", "fallback")
    embedding_backend = grounding_bundle.get("embedding_backend")
    memory_suffix = f" Memory context: {memory}." if memory else ""
    trust_suffix = f" Trusted claims used: {len(trusted_claims)}." if trusted_claims else ""
    context_suffix = f" Retrieval mode: {context_type}." if context_type else ""
    backend_suffix = f" Embedding backend: {embedding_backend}." if embedding_backend else ""
    return {
        "kind": "answer",
        "answer": (
            f"Grounded guidance for '{query}': review the cited source and follow the indicated "
            f"authority or procedure.{context_suffix}{backend_suffix}{memory_suffix}{trust_suffix}"
        ),
        "next_step": "Check the cited rule or procedure and verify your eligibility details.",
        "citations": grounding_bundle["citations"],
        "trusted": True,
    }

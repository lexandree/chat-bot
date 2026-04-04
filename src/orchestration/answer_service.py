"""Answer synthesis with explicit citations."""

from __future__ import annotations

from app.settings import AppSettings
from retrieval.legal_reference_resolver import resolve_exact_reference
from retrieval.legal_traversal import traverse_structural_context
from .clarification_service import build_clarification_response, needs_clarification
from retrieval.trust_filter import filter_trusted_claims


def resolve_runtime_contour(
    requested_contour: str | None,
    settings: AppSettings,
) -> str:
    return requested_contour or settings.bulk_runtime_contour


def resolve_runtime_backend_metadata(
    runtime_contour: str,
    settings: AppSettings,
) -> dict[str, str]:
    if runtime_contour == "managed_paid":
        return {
            "runtime_contour": runtime_contour,
            "effective_llm_backend": settings.bulk_managed_llm_backend,
            "effective_embedding_backend": settings.bulk_managed_embedding_backend,
            "llm_model_id": settings.bulk_managed_llm_backend,
            "embedding_model_id": settings.bulk_managed_embedding_backend,
        }
    if runtime_contour == "operator_managed":
        return {
            "runtime_contour": runtime_contour,
            "effective_llm_backend": settings.bulk_operator_llm_backend,
            "effective_embedding_backend": settings.bulk_operator_embedding_backend,
            "llm_model_id": settings.bulk_operator_llm_backend,
            "embedding_model_id": settings.bulk_operator_embedding_backend,
        }
    raise ValueError(f"Unsupported runtime contour: {runtime_contour}")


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
        "trusted_claim_count": len(trusted_claims),
    }


def resolve_structural_legal_answer(
    *,
    query_text: str,
    sections: list[dict[str, object]],
    edges: list[dict[str, object]],
    default_law_code: str | None = None,
    as_of: str | None = None,
) -> dict[str, object] | None:
    resolved = resolve_exact_reference(
        sections,
        query_text,
        as_of=as_of,
        default_law_code=default_law_code,
    )
    if resolved is None:
        return None
    related = traverse_structural_context(
        str(resolved["section_id"]),
        sections_by_id={str(section["section_id"]): section for section in sections},
        edges=edges,
    )
    return {
        "kind": "legal_reference",
        "section": resolved,
        "related_sections": related,
        "citations": [resolved, *related],
    }


def attach_semantic_candidates(
    grounding_bundle: dict[str, object],
    proposition_candidates: list[dict[str, object]],
) -> dict[str, object]:
    updated = dict(grounding_bundle)
    updated["claims"] = [*grounding_bundle.get("claims", []), *proposition_candidates]
    return updated

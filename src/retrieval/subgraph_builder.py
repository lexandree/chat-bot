"""Build lightweight grounding context and citations."""

from __future__ import annotations


ENTRYPOINT_HINTS = {
    "user_query_embedding": "matched prior query phrasing",
    "legal_norm_embedding": "matched legal rule",
    "procedure_embedding": "matched procedural path",
    "knowledge_source_embedding": "matched supporting source",
    "fallback": "fallback semantic match",
}


def _derive_context_type(search_results: list[dict[str, object]]) -> str:
    indexes = {str(result.get("source_index", "fallback")) for result in search_results}
    if "procedure_embedding" in indexes:
        return "procedure-first"
    if "legal_norm_embedding" in indexes:
        return "rule-first"
    if "knowledge_source_embedding" in indexes:
        return "source-first"
    if "user_query_embedding" in indexes:
        return "query-first"
    return "fallback"


def build_grounding_bundle(query_record: dict[str, object], search_results: list[dict[str, object]]) -> dict[str, object]:
    citations = []
    for index, result in enumerate(search_results, start=1):
        source_index = str(result.get("source_index", "fallback"))
        citations.append(
            {
                "citation_id": f"C{index}",
                "label": result.get("labels", ["KnowledgeSource"])[0],
                "snippet": result.get("text", ""),
                "score": result.get("score", 0.0),
                "source_index": source_index,
                "hint": ENTRYPOINT_HINTS.get(source_index, "matched graph entrypoint"),
            }
        )
    return {
        "query": query_record,
        "results": search_results,
        "citations": citations,
        "context_type": _derive_context_type(search_results),
    }

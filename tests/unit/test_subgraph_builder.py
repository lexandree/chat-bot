from retrieval.subgraph_builder import build_grounding_bundle


def test_subgraph_builder_adds_context_type_and_hints():
    query = {"normalized_text": "какие документы нужны"}
    results = [
        {
            "text": "Submit support request",
            "score": 0.9,
            "labels": ["Procedure"],
            "source_index": "procedure_embedding",
        }
    ]
    bundle = build_grounding_bundle(query, results)
    assert bundle["context_type"] == "procedure-first"
    assert bundle["citations"][0]["hint"] == "matched procedural path"


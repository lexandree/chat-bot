from retrieval.backend_health import InteractiveBackendState
from retrieval.embedding_backend import EmbeddingBackendRouter
from retrieval.embedding_profile import (
    INTERACTIVE_ROUTING_MODE,
    LOCAL_ONLY_ROUTING_MODE,
    EmbeddingBackendConfig,
    EmbeddingProfile,
)
from retrieval.embedding_service import EmbeddingService


class ToggleClient:
    def __init__(self, name: str, healthy: bool = True):
        self.name = name
        self.healthy = healthy
        self.calls = 0

    def embed(self, texts: list[str], *, task: str = "retrieval.query") -> list[list[float]]:
        self.calls += 1
        if not self.healthy:
            raise RuntimeError(f"{self.name} unavailable")
        seed = 0.25 if self.name == "local" else 0.75
        return [[seed, seed] for _ in texts]

    def healthcheck(self) -> bool:
        return self.healthy

    def runtime_metadata(self):
        return {"client": self.name}


def _profile():
    return EmbeddingProfile(
        profile_id="profile-1",
        provider="jina_local",
        model="jina-q8",
        variant="Q8",
        dim=2,
        normalized=True,
    )


def _router(local_client: ToggleClient, hosted_client: ToggleClient):
    return EmbeddingBackendRouter(
        local_client=local_client,
        hosted_client=hosted_client,
        local_config=EmbeddingBackendConfig(
            backend_name="llama_server_local",
            routing_mode=LOCAL_ONLY_ROUTING_MODE,
            base_url="http://local",
            model_name_or_alias="jina-q8",
        ),
        hosted_config=EmbeddingBackendConfig(
            backend_name="jina_api",
            routing_mode=INTERACTIVE_ROUTING_MODE,
            base_url="http://hosted",
            model_name_or_alias="jina-api",
        ),
        health_state=InteractiveBackendState(healthcheck_seconds=0, recovery_successes=1),
    )


def test_query_embedding_failover_and_recovery():
    local = ToggleClient("local", healthy=True)
    hosted = ToggleClient("hosted", healthy=True)
    embedder = EmbeddingService(
        "fallback-hash-v1",
        dimensions=2,
        backend_router=_router(local, hosted),
        profile=_profile(),
    )
    first = embedder.encode_query_with_metadata("hello")
    assert first["backend_name"] == "llama_server_local"
    local.healthy = False
    second = embedder.encode_query_with_metadata("hello")
    assert second["backend_name"] == "jina_api"
    local.healthy = True
    third = embedder.encode_query_with_metadata("hello")
    assert third["backend_name"] == "llama_server_local"


def test_query_embedding_records_effective_backend_metadata():
    local = ToggleClient("local", healthy=False)
    hosted = ToggleClient("hosted", healthy=True)
    embedder = EmbeddingService(
        "fallback-hash-v1",
        dimensions=2,
        backend_router=_router(local, hosted),
        profile=_profile(),
    )
    payload = embedder.encode_query_with_metadata("status")
    assert payload["backend_name"] == "jina_api"
    assert payload["routing_mode"] == "prefer_local_with_api_failover"
    assert payload["runtime_metadata"]["client"] == "hosted"


def test_managed_paid_enrichment_run_records_effective_backend_metadata():
    from app.settings import AppSettings
    from ingestion.reindex_service import execute_enrichment_run

    result = execute_enrichment_run(
        [{"source_id": "law-1"}],
        run_name="legal-run",
        source_scope_ref="scope-1",
        question_set_ref="set-1",
        mode="enriched",
        runtime_contour="managed_paid",
        settings=AppSettings(),
    )
    summary = result["summary"]
    assert summary["runtime_contour"] == "managed_paid"
    assert summary["effective_llm_backend"] == "paid_api"
    assert summary["effective_embedding_backend"] == "jina_api"

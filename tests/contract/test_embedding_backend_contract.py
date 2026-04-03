from retrieval.backend_health import InteractiveBackendState
from retrieval.embedding_backend import EmbeddingBackendRouter
from retrieval.embedding_profile import (
    INTERACTIVE_ROUTING_MODE,
    LOCAL_ONLY_ROUTING_MODE,
    EmbeddingBackendConfig,
    EmbeddingProfile,
)


class FakeClient:
    def __init__(self, name: str, healthy: bool = True):
        self.name = name
        self.healthy = healthy
        self.calls: list[list[str]] = []

    def embed(self, texts: list[str], *, task: str = "retrieval.query") -> list[list[float]]:
        self.calls.append(texts)
        if not self.healthy:
            raise RuntimeError(f"{self.name} unavailable")
        return [[0.5, 0.5] for _ in texts]

    def healthcheck(self) -> bool:
        return self.healthy

    def runtime_metadata(self):
        return {"client": self.name}


def _profile() -> EmbeddingProfile:
    return EmbeddingProfile(
        profile_id="profile-1",
        provider="jina_local",
        model="jina-q8",
        variant="Q8",
        dim=2,
        normalized=True,
    )


def _router(local_healthy: bool = True, hosted_healthy: bool = True) -> EmbeddingBackendRouter:
    return EmbeddingBackendRouter(
        local_client=FakeClient("local", healthy=local_healthy),
        hosted_client=FakeClient("hosted", healthy=hosted_healthy),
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


def test_interactive_failover_uses_hosted_when_local_is_unhealthy():
    router = _router(local_healthy=False)
    result = router.embed(
        ["Query: help"],
        kind="query",
        routing_mode=INTERACTIVE_ROUTING_MODE,
        profile=_profile(),
    )
    assert result.backend_name == "jina_api"


def test_local_only_raises_when_local_backend_is_unhealthy():
    router = _router(local_healthy=False)
    try:
        router.embed(
            ["Document: text"],
            kind="document",
            routing_mode=LOCAL_ONLY_ROUTING_MODE,
            profile=_profile(),
        )
    except RuntimeError as exc:
        assert "Local backend unavailable" in str(exc)
    else:  # pragma: no cover - defensive
        raise AssertionError("Expected local_only routing to fail")


def test_runtime_contour_metadata_resolves_operator_managed_defaults():
    from app.settings import AppSettings
    from orchestration.answer_service import resolve_runtime_backend_metadata

    settings = AppSettings()
    metadata = resolve_runtime_backend_metadata("operator_managed", settings)
    assert metadata["effective_llm_backend"] == "operator_remote"
    assert metadata["effective_embedding_backend"] == "llama_server_local"

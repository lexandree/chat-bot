"""Application composition root."""

from __future__ import annotations

from app.settings import load_settings
from graph.neo4j_client import Neo4jClient
from graph.repositories import build_core_repositories
from memory.memory_repository import MemoryRepository
from review.claim_repository import ClaimRepository
from review.review_task_repository import ReviewTaskRepository
from retrieval.backend_health import InteractiveBackendState
from retrieval.embedding_backend import EmbeddingBackendRouter
from retrieval.embedding_profile import (
    INTERACTIVE_ROUTING_MODE,
    LOCAL_ONLY_ROUTING_MODE,
    EmbeddingBackendConfig,
    EmbeddingProfile,
)
from retrieval.embedding_service import EmbeddingService
from retrieval.jina_api_client import JinaApiClient
from retrieval.llama_server_client import LlamaServerClient
from evaluation.load_cases import load_validation_question_set
from evaluation.run_benchmark import compare_validation_modes


def build_application() -> dict[str, object]:
    settings = load_settings()
    neo4j_client = Neo4jClient(settings.neo4j_uri, settings.neo4j_username, settings.neo4j_password)
    repositories = build_core_repositories(neo4j_client)
    profile = EmbeddingProfile(
        profile_id=settings.embedding_profile_id,
        provider=settings.embedding_provider,
        model=settings.embedding_model,
        variant=settings.embedding_variant,
        dim=settings.embedding_vector_dimensions,
        normalized=settings.embedding_normalized,
        query_task=settings.embedding_query_task,
        document_task=settings.embedding_document_task,
    )
    router = None
    if settings.enable_embedding_router:
        router = EmbeddingBackendRouter(
            local_client=LlamaServerClient(
                settings.llama_server_url,
                settings.embedding_model,
            ),
            hosted_client=JinaApiClient(
                settings.jina_api_base_url,
                settings.jina_api_key,
                settings.embedding_model,
            ),
            local_config=EmbeddingBackendConfig(
                backend_name="llama_server_local",
                routing_mode=LOCAL_ONLY_ROUTING_MODE,
                base_url=settings.llama_server_url,
                model_name_or_alias=settings.embedding_model,
            ),
            hosted_config=EmbeddingBackendConfig(
                backend_name="jina_api",
                routing_mode=INTERACTIVE_ROUTING_MODE,
                base_url=settings.jina_api_base_url,
                model_name_or_alias=settings.embedding_model,
            ),
            health_state=InteractiveBackendState(
                healthcheck_seconds=settings.backend_healthcheck_seconds,
                recovery_successes=settings.backend_recovery_successes,
                failure_threshold=settings.backend_failure_threshold,
            ),
        )
    return {
        "settings": settings,
        "neo4j_client": neo4j_client,
        "embedding_profile": profile,
        "embedding_backend_router": router,
        "embedder": EmbeddingService(
            settings.embedding_model,
            dimensions=settings.embedding_vector_dimensions,
            model_path=settings.embedding_model_path,
            normalized=settings.embedding_normalized,
            backend_router=router,
            profile=profile,
        ),
        "user_query_repository": repositories["user_query"],
        "memory_repository": MemoryRepository(),
        "claim_repository": ClaimRepository(),
        "review_task_repository": ReviewTaskRepository(),
    }


def run_validation_cycle(
    services: dict[str, object],
    fixture_path: str | None = None,
) -> dict[str, object]:
    settings = services["settings"]
    path = fixture_path or settings.bulk_validation_fixture_path
    question_set = load_validation_question_set(path)
    return compare_validation_modes(question_set, services)

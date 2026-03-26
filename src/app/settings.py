"""Environment-driven settings for the chatbot application."""

from __future__ import annotations

from dataclasses import dataclass
import os


SUPPORTED_BACKENDS = {"jina_api", "llama_server_local"}
SUPPORTED_ROUTING_MODES = {"prefer_local_with_api_failover", "local_only"}


def _split_csv(value: str) -> list[str]:
    return [part.strip() for part in value.split(",") if part.strip()]


@dataclass(slots=True)
class AppSettings:
    telegram_bot_token: str = ""
    telegram_allowed_chat_ids: tuple[int, ...] = ()
    openai_api_key: str = ""
    neo4j_uri: str = "bolt://localhost:7687"
    neo4j_username: str = "neo4j"
    neo4j_password: str = ""
    postgres_dsn: str = "postgresql://postgres:postgres@localhost:5432/graph_chatbot"
    embedding_model: str = "jina-embeddings-v5-text-small-retrieval-GGUF"
    embedding_model_path: str = ""
    enable_embedding_router: bool = False
    embedding_vector_dimensions: int = 1024
    embedding_normalized: bool = True
    embedding_variant: str = "Q8"
    embedding_profile_id: str = "jina_v5_q8_1024_norm_v1"
    embedding_provider: str = "jina_local"
    embedding_query_task: str = "retrieval.query"
    embedding_document_task: str = "retrieval.passage"
    jina_api_base_url: str = "https://api.jina.ai/v1/embeddings"
    jina_api_key: str = ""
    llama_server_url: str = "http://127.0.0.1:8080/v1/embeddings"
    interactive_routing_mode: str = "prefer_local_with_api_failover"
    graph_write_routing_mode: str = "local_only"
    backend_healthcheck_seconds: int = 15
    backend_recovery_successes: int = 2
    backend_failure_threshold: int = 1
    memory_retention_days: int = 30
    log_level: str = "INFO"

    @classmethod
    def from_env(cls) -> "AppSettings":
        allowed = tuple(
            int(chat_id) for chat_id in _split_csv(os.getenv("TELEGRAM_ALLOWED_CHAT_IDS", ""))
        )
        return cls(
            telegram_bot_token=os.getenv("TELEGRAM_BOT_TOKEN", ""),
            telegram_allowed_chat_ids=allowed,
            openai_api_key=os.getenv("OPENAI_API_KEY", ""),
            neo4j_uri=os.getenv("NEO4J_URI", "bolt://localhost:7687"),
            neo4j_username=os.getenv("NEO4J_USERNAME", "neo4j"),
            neo4j_password=os.getenv("NEO4J_PASSWORD", ""),
            postgres_dsn=os.getenv(
                "POSTGRES_DSN",
                "postgresql://postgres:postgres@localhost:5432/graph_chatbot",
            ),
            embedding_model=os.getenv(
                "EMBEDDING_MODEL", "jina-embeddings-v5-text-small-retrieval-GGUF"
            ),
            embedding_model_path=os.getenv("EMBEDDING_MODEL_PATH", ""),
            enable_embedding_router=os.getenv("ENABLE_EMBEDDING_ROUTER", "false").strip().lower()
            in {"1", "true", "yes", "on"},
            embedding_vector_dimensions=int(os.getenv("EMBEDDING_VECTOR_DIMENSIONS", "1024")),
            embedding_normalized=os.getenv("EMBEDDING_NORMALIZED", "true").strip().lower()
            in {"1", "true", "yes", "on"},
            embedding_variant=os.getenv("EMBEDDING_VARIANT", "Q8"),
            embedding_profile_id=os.getenv(
                "EMBEDDING_PROFILE_ID", "jina_v5_q8_1024_norm_v1"
            ),
            embedding_provider=os.getenv("EMBEDDING_PROVIDER", "jina_local"),
            embedding_query_task=os.getenv("EMBEDDING_QUERY_TASK", "retrieval.query"),
            embedding_document_task=os.getenv(
                "EMBEDDING_DOCUMENT_TASK", "retrieval.passage"
            ),
            jina_api_base_url=os.getenv(
                "JINA_API_BASE_URL", "https://api.jina.ai/v1/embeddings"
            ),
            jina_api_key=os.getenv("JINA_API_KEY", ""),
            llama_server_url=os.getenv(
                "LLAMA_SERVER_URL", "http://127.0.0.1:8080/v1/embeddings"
            ),
            interactive_routing_mode=os.getenv(
                "INTERACTIVE_EMBEDDING_ROUTING_MODE", "prefer_local_with_api_failover"
            ),
            graph_write_routing_mode=os.getenv(
                "GRAPH_WRITE_EMBEDDING_ROUTING_MODE", "local_only"
            ),
            backend_healthcheck_seconds=int(os.getenv("BACKEND_HEALTHCHECK_SECONDS", "15")),
            backend_recovery_successes=int(os.getenv("BACKEND_RECOVERY_SUCCESSES", "2")),
            backend_failure_threshold=int(os.getenv("BACKEND_FAILURE_THRESHOLD", "1")),
            memory_retention_days=int(os.getenv("MEMORY_RETENTION_DAYS", "30")),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
        ).validated()

    def validated(self) -> "AppSettings":
        if self.embedding_variant.upper() == "XXS":
            raise ValueError("XXS Jina variants are disabled for this project")
        if self.interactive_routing_mode not in SUPPORTED_ROUTING_MODES:
            raise ValueError(
                f"Unsupported interactive routing mode: {self.interactive_routing_mode}"
            )
        if self.graph_write_routing_mode != "local_only":
            raise ValueError("Graph-write workflows must use local_only routing")
        if self.embedding_provider not in {"jina_local", "jina_api"}:
            raise ValueError(f"Unsupported embedding provider: {self.embedding_provider}")
        if self.embedding_vector_dimensions <= 0:
            raise ValueError("Embedding dimensions must be positive")
        if self.backend_healthcheck_seconds <= 0:
            raise ValueError("Healthcheck interval must be positive")
        if self.backend_recovery_successes <= 0:
            raise ValueError("Recovery success threshold must be positive")
        if self.backend_failure_threshold <= 0:
            raise ValueError("Failure threshold must be positive")
        return self


def load_settings() -> AppSettings:
    """Load application settings from environment variables."""

    return AppSettings.from_env()

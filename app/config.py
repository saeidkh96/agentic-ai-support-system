from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # =========================
    # Application
    # =========================

    app_name: str = Field(
        default="Agentic AI Support System",
        alias="APP_NAME",
    )

    app_version: str = Field(
        default="1.0.0",
        alias="APP_VERSION",
    )

    debug: bool = Field(
        default=False,
        alias="DEBUG",
    )

    # =========================
    # Logging
    # =========================

    log_level: str = Field(
        default="INFO",
        alias="LOG_LEVEL",
    )

    # =========================
    # API
    # =========================

    api_prefix: str = Field(
        default="/api/v1",
        alias="API_PREFIX",
    )

    # =========================
    # Ollama
    # =========================

    ollama_model: str = Field(
        default="qwen2.5:7b",
        alias="OLLAMA_MODEL",
    )

    ollama_base_url: str = Field(
        default="http://localhost:11434",
        alias="OLLAMA_BASE_URL",
    )

    # =========================
    # Embeddings
    # =========================

    embedding_model: str = Field(
        default="sentence-transformers/all-MiniLM-L6-v2",
        alias="EMBEDDING_MODEL",
    )

    # =========================
    # Vector Database
    # =========================

    chroma_path: str = Field(
        default="data/chroma_db",
        alias="CHROMA_PATH",
    )

    retrieval_top_k: int = Field(
        default=2,
        alias="RETRIEVAL_TOP_K",
        ge=1,
    )

    retrieval_max_distance: float = Field(
        default=0.6,
        alias="RETRIEVAL_MAX_DISTANCE",
        ge=0.0,
        le=2.0,
    )

    # =========================
    # Pydantic Settings
    # =========================

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        populate_by_name=True,
    )


@lru_cache
def get_settings() -> Settings:
    """
    Returns a cached Settings instance.
    This ensures the configuration is loaded only once.
    """
    return Settings()


settings = get_settings()
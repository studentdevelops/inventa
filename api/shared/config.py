"""Configuration loader.

ARCHITECTURE NOTE: All runtime configuration comes from environment variables
through `pydantic-settings`. No settings are read from inside feature modules.

Environment variables MUST be documented in `docs/architecture/CONFIG.md`.
"""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings.

    TODO(implementation): define every environment variable the platform
    supports. The skeleton declares the major categories; the implementing
    team must extend with concrete keys, validation rules, and secrets
    references. No business logic lives here.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # --- Runtime ---
    app_name: str = "inventa"
    environment: str = Field(default="development")  # development | staging | production
    debug: bool = False
    cors_allow_origins: list[str] = Field(default_factory=list)

    # --- Database ---
    database_url: str = ""  # postgresql://...
    database_pool_size: int = 10
    database_echo: bool = False

    # --- Redis ---
    redis_url: str = ""

    # --- Object storage ---
    storage_endpoint: str = ""
    storage_bucket: str = ""
    storage_access_key: str = ""
    storage_secret_key: str = ""

    # --- Queue / workers ---
    queue_backend: str = "arq"  # arq | celery | rq
    queue_broker_url: str = ""

    # --- Auth / sessions ---
    jwt_secret: str = ""
    jwt_access_ttl_seconds: int = 900
    jwt_refresh_ttl_seconds: int = 2_592_000
    mfa_required: bool = False

    # --- Billing integrations ---
    payment_provider: str = "razorpay"  # razorpay | stripe | custom
    payment_webhook_secret: str = ""

    # --- Compliance ---
    default_jurisdiction_code: str = "IN"  # launch jurisdiction
    compliance_provider: str = "custom"

    # --- PWA / Offline ---
    catalog_snapshot_max_age_seconds: int = 86_400
    offline_negative_stock_ceiling: int = 5

    # --- Observability ---
    log_level: str = "INFO"
    otel_exporter_otlp_endpoint: str = ""
    metrics_namespace: str = "inventa"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return cached settings instance.

    TODO(implementation): add override hooks for tests.
    """
    return Settings()

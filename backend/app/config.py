"""Application configuration loaded from environment variables."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """EquipPulse application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "EquipPulse"
    app_version: str = "1.0.0"
    env_name: str = "development"
    build_sha: str = "local-dev"
    deployment_version: str = "1.0.0-local"

    # Database: SQLite by default, PostgreSQL-compatible via SQLAlchemy URL
    database_url: str = "sqlite:///./data/equippulse.db"

    # Security / Auth
    secret_key: str = "equippulse-demo-dev-secret-change-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 480

    # CORS - comma-separated list of allowed origins
    cors_origins: str = (
        "http://localhost:5173,http://localhost:8080,http://127.0.0.1:5173,http://127.0.0.1:8080"
    )

    # Configurable Equipment Health Thresholds
    engine_temp_warning_c: float = 95.0
    engine_temp_critical_c: float = 108.0
    vibration_warning_mms: float = 7.0
    vibration_critical_mms: float = 11.0
    fuel_low_warning_pct: float = 20.0
    fuel_low_critical_pct: float = 10.0
    service_hours_warning_interval: float = 500.0

    @property
    def cors_origin_list(self) -> list[str]:
        """Parse comma-separated CORS origins."""
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return cached application settings."""
    return Settings()

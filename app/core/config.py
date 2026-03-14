from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    project_name: str = "GalliSwad API"
    api_v1_prefix: str = "/api/v1"
    database_url: str = "postgresql+psycopg://galliswad:galliswad@localhost:5432/galliswad"
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str = "change-me"
    access_token_expire_minutes: int = 60 * 24
    jwt_algorithm: str = "HS256"
    media_root: str = "./media"
    media_url: str = "/media"
    storage_backend: str = "local"
    s3_bucket: str = ""
    s3_region: str = ""
    s3_endpoint_url: str = ""
    s3_access_key_id: str = ""
    s3_secret_access_key: str = ""
    qr_base_url: str = "https://galliswad.in/stall"
    review_distance_meters: int = 50
    nearby_cache_ttl_seconds: int = 60
    rate_limit_default: str = "100/minute"
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])

    @property
    def media_path(self) -> Path:
        return Path(self.media_root).resolve()


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

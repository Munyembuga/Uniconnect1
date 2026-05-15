from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_SQLITE_URL = f"sqlite+aiosqlite:///{(BASE_DIR / 'app.db').as_posix()}"


class Settings(BaseSettings):
    app_name: str = "UniConnectAI Backend"
    app_env: str = "development"
    debug: bool = False

    database_url: str = Field(
        default=DEFAULT_SQLITE_URL,
        alias="DATABASE_URL",
    )

    jwt_secret_key: str = Field(default="change-me", alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=120, alias="JWT_EXPIRE_MINUTES")

    ai_provider: str = Field(default="openai", alias="AI_PROVIDER")
    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    gemini_api_key: str = Field(default="", alias="GEMINI_API_KEY")
    llm_temperature: float = Field(default=0.1, alias="LLM_TEMPERATURE")

    embedding_model: str = Field(default="sentence-transformers/all-MiniLM-L6-v2", alias="EMBEDDING_MODEL")
    chroma_path: str = Field(default=str(BASE_DIR / "chroma_db"), alias="CHROMA_PATH")

    upload_dir: str = Field(default=str(BASE_DIR / "uploads"), alias="UPLOAD_DIR")
    max_upload_size_mb: int = Field(default=10, alias="MAX_UPLOAD_SIZE_MB")

    rate_limit_default: str = Field(default="60/minute", alias="RATE_LIMIT_DEFAULT")
    confidence_threshold: float = Field(default=0.3, alias="CONFIDENCE_THRESHOLD")

    cors_origins: str = Field(default="*", alias="CORS_ORIGINS")

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        populate_by_name=True,
        extra="ignore",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()

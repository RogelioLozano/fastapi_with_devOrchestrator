"""Application configuration settings."""
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings from environment variables."""

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    app_name: str = Field("FastAPI App", alias="APP_NAME")
    app_version: str = Field("0.1.0", alias="APP_VERSION")
    environment: str = Field("development", alias="ENVIRONMENT")
    debug: bool = Field(True, alias="DEBUG")
    uvicorn_host: str = Field("127.0.0.1", alias="UVICORN_HOST")
    uvicorn_port: int = Field(8000, alias="UVICORN_PORT")
    database_url: str = Field("sqlite:///./test.db", alias="DATABASE_URL")


@lru_cache()
def get_settings() -> Settings:
    """Get application settings with caching."""
    return Settings()

"""Configuration settings from .env file"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from .env file"""

    max_docs: int = 1000
    log_level: str = "INFO"
    debug: bool = False
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/document_store"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

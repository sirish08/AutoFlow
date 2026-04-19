import logging
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    database_url: str = "sqlite+aiosqlite:///./autoflow.db"

    # Logging
    log_level: str = "INFO"

    # API Keys (optional, can be set via environment variables)
    anthropic_api_key: str | None = None
    openai_api_key: str | None = None

    # Scheduler settings
    scheduler_enabled: bool = True
    scheduler_timezone: str = "UTC"
    scheduler_pool_size: int = 10
    max_concurrent_runs: int = 5

    # Execution settings
    execution_timeout_seconds: int = 3600  # 1 hour default timeout per workflow
    http_request_timeout: float = 30.0

    # Server settings
    server_host: str = "127.0.0.1"
    server_port: int = 8000

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False

    def get_db_url(self) -> str:
        """Get SQLAlchemy database URL."""
        return self.database_url

    def setup_logging(self) -> logging.Logger:
        """Configure logging based on settings."""
        logging.basicConfig(
            level=getattr(logging, self.log_level.upper()),
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        )
        return logging.getLogger("autoflow")


# Global settings instance
settings = Settings()
logger = settings.setup_logging()

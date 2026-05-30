from __future__ import annotations

from typing import List, Optional

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Agent-Auth API"
    api_prefix: str = "/api/v1"
    token_ttl_seconds: int = 600
    default_currency: str = "TRY"
    cors_origins: List[str] = ["*"]
    redis_url: Optional[str] = None

    class Config:
        env_file = ".env"


settings = Settings()

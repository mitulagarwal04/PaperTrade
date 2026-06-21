from decimal import Decimal
from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(".env", "~/.papertrade/secrets.env"),
        env_file_encoding="utf-8",
    )

    database_url: str
    database_pass: Optional[str] = None
    debug: bool = False
    log_level: str = "INFO"
    price_update_interval: int = 5
    cache_ttl_seconds: int = 300
    inr_usd_rate: Decimal = Decimal("83.0")

    coingecko_api_key: Optional[str] = None
    alphavantage_api_key: Optional[str] = None
    finnhub_api_key: Optional[str] = None

    newsapi_key: Optional[str] = None

    anthropic_api_key: Optional[str] = None
    deepseek_api_key: Optional[str] = None
    nvidia_api_key: Optional[str] = None
    opencode_zen_api_key: Optional[str] = None

    llm_provider: str = ""
    llm_model: str = ""


@lru_cache
def get_settings() -> Settings:
    return Settings()

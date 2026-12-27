from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://postgres:changeme@postgres_container:5432/bible_app"
    ESV_API_KEY: str = ""
    SELFHOSTED_BIBLE_URL: str = "http://localhost:5010"
    BIBLE_GO_API_URL: str = "http://localhost:8084"
    SECRET_KEY: str = "changeme"
    ESV_CACHE_MAX_VERSES: int = 490  # Stay under the 500-verse ESV license limit

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()

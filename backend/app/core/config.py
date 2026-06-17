from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    DATABASE_URL: str = (
        "mysql+aiomysql://ArminGrobbelaar:i%262%23Ya6ahhR4Xp.ef.PZ@mariadb-mariadb-1:3306/bible_app"
    )
    ESV_API_KEY: str = ""
    BIBLE_GO_API_URL: str = "http://localhost:8084"
    SECRET_KEY: str = "changeme"
    ESV_CACHE_MAX_VERSES: int = 490  # Stay under the 500-verse ESV license limit

    class Config:
        env_file = ".env"


@lru_cache
def get_settings() -> Settings:
    return Settings()

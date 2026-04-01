from pydantic_settings import BaseSettings
from functools import lru_cache
import os


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://postgres:hSg8vrqSb9SYT1Eg@35.214.22.65/asset_identification_scheme"
    google_application_credentials: str = "testgke-412710-fded8bee5457.json"
    environment: str = "development"
    api_key: str = "development-api-key"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()

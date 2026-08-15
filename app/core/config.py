from pydantic_settings import BaseSettings, SettingsConfigDict  

from functools import lru_cache

class Settings(BaseSettings):

    DATABASE_HOST:str
    DATABASE_PORT:int
    DATABASE_USER:str
    DATABASE_PASSWORD:str
    DATABASE_NAME:str

    JWT_SECRET_KEY:str
    JWT_ALGORITHM:str
    ACCESS_TOKEN_EXPIRE_MINUTES:int

    API_PREFIX:str

    MINIO_URL:str
    MINIO_ACCOUNT:str
    MINIO_PASSWORD:str
    MINIO_BUCKET:str

    @property
    def DATABASE_URL(self) -> str:

        return (
            f"postgresql+asyncpg://"
            f"{self.DATABASE_USER}:"
            f"{self.DATABASE_PASSWORD}@"
            f"{self.DATABASE_HOST}:"
            f"{self.DATABASE_PORT}/"
            f"{self.DATABASE_NAME}"
        )  

    @property
    def ALEMBIC_URL(self) -> str:

        return (
            f"postgresql+psycopg2://"
            f"{self.DATABASE_USER}:"
            f"{self.DATABASE_PASSWORD}@"
            f"{self.DATABASE_HOST}:"
            f"{self.DATABASE_PORT}/"
            f"{self.DATABASE_NAME}"
        )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

@lru_cache
def get_settings():
    settings = Settings() # type: ignore

    # print(f"Database URL: {settings.DATABASE_URL}")
    # print(f"Alembic URL: {settings.ALEMBIC_URL}")

    # print(f"Minio URL: {settings.MINIO_URL}")
    return settings

settings = get_settings()
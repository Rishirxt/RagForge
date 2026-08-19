from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = (
        "postgresql+asyncpg://ragforge:ragforge@localhost:5433/ragforge"
    )

    class Config:
        env_file = ".env"


settings = Settings()

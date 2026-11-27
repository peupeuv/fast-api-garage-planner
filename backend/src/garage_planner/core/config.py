from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+asyncpg://garage:garage@localhost:5433/garage"
    test_database_url: str = "postgresql+asyncpg://garage:garage@localhost:5433/garage_test"


settings = Settings()

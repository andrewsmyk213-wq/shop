from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "shop-api"
    database_url: str = "postgresql+asyncpg://shop:shop@localhost:5432/shop"


settings = Settings()

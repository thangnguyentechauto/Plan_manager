from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)

    # Database
    database_url: str
    redis_url: str = "redis://localhost:6379"

    # JWT
    jwt_secret: str
    jwt_refresh_secret: str
    jwt_expires_minutes: int = 15
    refresh_expires_days: int = 7

    # App
    allowed_origins: list[str] = ["http://localhost:3000"]
    debug: bool = False
    app_version: str = "1.0.0"


settings = Settings()

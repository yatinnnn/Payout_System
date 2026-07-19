from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://postgres:postgres@db:5432/payouts"
    app_env: str = "dev"
    admin_api_key: str = "dev-admin-key"
    advance_rate_bps: int = 1000  # 10.00% in basis points
    withdrawal_cooldown_hours: int = 24


settings = Settings()

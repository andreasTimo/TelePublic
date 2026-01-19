from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    telegram_bot_token: str
    telegram_webhook_url: str
    telegram_webhook_secret: str
    payment_api_base_url: str
    database_url: str
    dm_client_id: str
    dm_client_secret: str
    dm_username: str
    dm_password: str
    dm_scope: str

    class Config:
        env_file = ".env"
        extra = 'ignore'

settings = Settings()

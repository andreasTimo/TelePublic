from pydantic_settings import BaseSettings

from pydantic import computed_field


class Settings(BaseSettings):
    database_url: str
    public_url: str
    paypal_env: str
    paypal_client_id: str
    paypal_client_secret: str
    paypal_webhook_id: str

    @computed_field
    @property
    def paypal_api_base_url(self) -> str:
        if self.paypal_env == "live":
            return "https://api-m.paypal.com"
        return "https://api-m.sandbox.paypal.com"

    class Config:
        env_file = ".env"
        extra = 'ignore'

settings = Settings()

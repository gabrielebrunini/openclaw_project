from pydantic import BaseSettings, field_validator


class Settings(BaseSettings):
    openclaw_model: str = "openclaw-alpha"
    openclaw_endpoint: str = "http://localhost:8000/agent"
    api_key: str | None = None
    smtp_sender: str
    smtp_username: str
    smtp_password: str
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    twilio_account_sid: str
    twilio_auth_token: str
    twilio_whatsapp_from: str
    whatsapp_allowed_number: str
    agent_public_url: str
    allowed_scripts: tuple[str, ...] = ("server/scripts/status.sh",)
    timezone: str = "Europe/Zurich"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


    @field_validator("allowed_scripts", mode="before")
    @classmethod
    def _split_allowed_scripts(cls, value: str | tuple[str, ...]) -> tuple[str, ...]:
        if isinstance(value, str):
            return tuple(part.strip() for part in value.split(",") if part.strip())
        return value

def get_settings() -> Settings:
    return Settings()

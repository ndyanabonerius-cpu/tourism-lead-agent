from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    openai_api_key: str
    supabase_url: str
    supabase_service_key: str  # service role key (bypasses RLS)
    sendgrid_api_key: str
    from_email: str = "agent@yourdomain.com"
    from_name: str = "Travel Assistant"
    app_url: str = "http://localhost:8000"
    cron_secret: str = ""

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

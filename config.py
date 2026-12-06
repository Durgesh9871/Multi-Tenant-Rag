from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_name: str = "Multi-Tenant RAG"
    environment: str = "development"
    frontend_origin: str = "http://localhost:5173"

    logfire_service_name: str = "multi-tenant-rag"
    langsmith_tracing: bool = True
    langsmith_project: str = "multi-tenant-rag"
    database_url: str




settings = Settings()
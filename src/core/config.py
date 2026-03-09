from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "TransitOps Agent"
    app_env: str = "dev"
    app_host: str = "0.0.0.0"
    app_port: int = 8000

    qdrant_url: str = "http://localhost:6333"
    qdrant_collection: str = "transit_docs"

    model_provider: str = "ollama"
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:7b"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()
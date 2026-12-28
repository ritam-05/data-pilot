from typing import List, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """
    Application configuration validated by Pydantic.
    Automatically loads matching keys from the .env file.
    """
    project_name: str = "DataPilot Platform API"
    api_v1_str: str = "/api/v1"
    environment: str = "development"
    cors_origins: List[str] = ["http://localhost:3000"]

    # Supabase Metadata Store
    supabase_url: Optional[str] = None
    supabase_service_role_key: Optional[str] = None

    # Local Vector Database (ChromaDB via Docker)
    chroma_db_host: str = "localhost"
    chroma_db_port: int = 8001

    # Local AI Embeddings
    embedding_model_name: str = "BAAI/bge-small-en-v1.5"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

settings = Settings()

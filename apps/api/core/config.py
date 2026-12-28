from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List

class Settings(BaseSettings):
    """
    Application configuration validated by Pydantic.
    Automatically loads matching keys from the .env file.
    """
    project_name: str = "DataPilot Platform API"
    api_v1_str: str = "/api/v1"
    environment: str = "development"
    
    # CORS Configuration for local Next.js development
    cors_origins: List[str] = ["http://localhost:3000"]

    # Tells Pydantic to look for a .env file in the root directory
    model_config = SettingsConfigDict(
        env_file=".env", 
        env_file_encoding="utf-8", 
        extra="ignore"
    )

# Singleton settings instance
settings = Settings()

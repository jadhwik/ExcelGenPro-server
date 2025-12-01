from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    # PostgreSQL Configuration
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/excelgen_pro"
    database_name: str = "excelgen_pro"
    
    # JWT Configuration
    jwt_secret_key: str = "your-secret-key-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    
    # File Storage
    storage_path: str = "./storage"
    
    # Application Settings
    debug: bool = True
    api_v1_prefix: str = "/api/v1"
    
    # CORS Settings
    cors_origins: list = ["*"]
    cors_allow_credentials: bool = True
    cors_allow_methods: list = ["*"]
    cors_allow_headers: list = ["*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Create settings instance
settings = Settings()

# Ensure storage directory exists
os.makedirs(settings.storage_path, exist_ok=True)


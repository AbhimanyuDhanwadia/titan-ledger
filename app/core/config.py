"""
Configuration settings for Titan-Ledger application.
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings with environment variable support."""
    
    DATABASE_URL: str = "postgresql://titan:titan@localhost:5432/titan_ledger"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

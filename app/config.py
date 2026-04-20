from typing import List, Literal, Optional
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
import os

class Settings(BaseSettings):
    # API Settings
    PROJECT_NAME: str = "Insight API"
    ENV: str = "development"
    VERSION: str = "2.0.0"
    ALLOWED_ORIGINS: List[str] = ["*"]
    MAX_UPLOAD_SIZE_MB: int = 100
    
    # Database
    DATABASE_URL: str = "sqlite:///./insight.db"
    
    # LM Studio
    LM_STUDIO_BASE_URL: str = "http://localhost:1234/v1"
    LM_STUDIO_MODEL: str = "google/gemma-4-e2b"
    LM_STUDIO_TIMEOUT: int = 120
    LM_STUDIO_MAX_TOKENS: int = 4096
    LM_STUDIO_TEMPERATURE: float = 0.3
    
    # Gemini
    GEMINI_API_KEY: Optional[str] = None
    GEMINI_MODEL: str = "gemini-1.5-flash"
    GEMINI_MAX_TOKENS: int = 4096
    GEMINI_TEMPERATURE: float = 0.3
    
    # Analysis
    ANOMALY_Z_THRESHOLD: float = 3.0
    ANOMALY_IQR_MULTIPLIER: float = 1.5
    SANDBOX_TIMEOUT_SECONDS: int = 30
    
    # Storage
    DATA_DIR: str = "data"
    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

# Ensure data directory exists
os.makedirs("data", exist_ok=True)

settings = Settings()


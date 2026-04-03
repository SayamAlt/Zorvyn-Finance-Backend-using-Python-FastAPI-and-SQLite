from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    PROJECT_NAME: str = "Zorvyn Finance Backend"
    DATABASE_URL: str = "sqlite:///./finance.db"
    SECRET_KEY: str = "SUPER_SECRET_KEY_KEEP_IT_SAFE"  # In production, use environment variables
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Predefined Roles
    ROLES: List[str] = ["admin", "analyst", "viewer"]

    model_config = {"case_sensitive": True}

settings = Settings()

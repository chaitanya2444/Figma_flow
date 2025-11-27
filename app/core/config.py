from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    database_url: str = "postgresql://postgres:password@db:5432/figma_flow"
    figma_access_token: Optional[str] = None
    figma_token: Optional[str] = None
    openai_api_key: Optional[str] = None
    openrouter_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    ollama_model: str = "llama3.1"
    
    class Config:
        env_file = ".env"

settings = Settings()
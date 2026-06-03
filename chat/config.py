from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    openai_api_key: Optional[str] = None
    groq_api_key: str
    chunk_size: int = 500
    chunk_overlap: int = 50
    embedding_model: str = "all-MiniLM-L6-v2"
    groq_model: str = "llama-3.1-8b-instant"  # new
    chroma_collection: str = "pdf_chunks"

    class Config:
        env_file = ".env"

settings = Settings()
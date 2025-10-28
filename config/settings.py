from pydantic_settings import BaseSettings
from typing import Optional, ClassVar
import os

class Settings(BaseSettings):
    # API Keys
    GEMINI_API_KEY: str = "your-gemini-api-key-here"
    
    # Database
    DATABASE_URL: str = "sqlite:///financial_data.db"
    
    # Vector Database
    COLLECTION_NAME: str = "financial_documents"
    
    # Processing Settings
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    
    # Paths
    INPUT_DIR: str = "data/input"
    OUTPUT_DIR: str = "data/output"
    CACHE_DIR: str = "data/cache"
    PROCESSED_DIR: str = "data/processed"
    
    # Extraction
    USE_OCR: bool = True
    OCR_LANGUAGE: str = "fra+eng"
    
    # Processing
    MAX_WORKERS: int = 4
    
    # Vector DB
    VECTOR_DB_TYPE: str = "chromadb"
    
    # Models
    LLM_MODEL: str = "gemini-flash-latest"
    EMBEDDING_MODEL: str = "models/embedding-001"
    
    # Validation
    STRICT_VALIDATION: bool = True
    AUTO_FIX_DATES: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
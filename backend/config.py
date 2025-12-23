"""
Configuration settings for the RAG LLM system.
All settings for local models and system parameters - no API keys needed!
"""

from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Application Settings
    APP_NAME: str = "RAG Local LLM System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # Server Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Ollama Settings (optimized for speed)
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "phi3"  # Much faster than llama3.1 (3.8B vs 8B params)
    OLLAMA_TEMPERATURE: float = 0.3  # Lower = more focused, faster
    OLLAMA_MAX_TOKENS: int = 512  # Balanced for complete answers without excessive length
    OLLAMA_TIMEOUT: int = 60  # Increased timeout for slower systems
    
    # Embedding Settings (lighter model for better performance)
    EMBEDDING_MODEL: str = "sentence-transformers/paraphrase-MiniLM-L3-v2"
    EMBEDDING_DEVICE: str = "cpu"  # or "cuda" if GPU available
    
    # ChromaDB Settings
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    CHROMA_COLLECTION_NAME: str = "documents"
    
    # Document Processing Settings (optimized for performance)
    CHUNK_SIZE: int = 500  # Reduced for faster processing
    CHUNK_OVERLAP: int = 50  # Reduced overlap
    MAX_FILE_SIZE_MB: int = 50
    
    # RAG Settings
    TOP_K_RESULTS: int = 3  # Number of most relevant chunks to retrieve
    SIMILARITY_THRESHOLD: float = 0.0  # Not used (ChromaDB uses squared Euclidean distance)
    
    # CORS Settings
    CORS_ORIGINS: list = ["http://localhost:3000", "http://localhost:8080", "http://127.0.0.1:8080"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Global settings instance
settings = Settings()

"""
Configuration management for the API
"""

import os
from typing import Optional
from pathlib import Path

# Load .env before reading environment variables
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass  # dotenv optional; env vars must be set externally

class Settings:
    """Application settings"""
    
    # API Configuration
    API_TITLE: str = "Smart Expense Classifier API"
    API_DESCRIPTION: str = "AI-powered expense classification with Arabic-English code-switching support"
    API_VERSION: str = "1.0.0"
    
    # Server Configuration
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    WORKERS: int = int(os.getenv("WORKERS", "4"))
    RELOAD: bool = os.getenv("RELOAD", "False").lower() == "true"
    
    # Model Paths — Universal Model (10 categories, EN/AR/Mixed)
    BASE_DIR: Path = Path(__file__).parent.parent
    MODELS_DIR: Path = BASE_DIR / "models" / "universal"

    MODEL_PATH: Path = MODELS_DIR / "universal_logistic_regression.pkl"
    VECTORIZER_PATH: Path = MODELS_DIR / "universal_tfidf_vectorizer.pkl"
    LABEL_ENCODER_PATH: Path = MODELS_DIR / "universal_label_encoder.pkl"
    
    # Spelling Correction
    ENABLE_SPELLING_CORRECTION: bool = True
    GROQ_API_KEY: Optional[str] = os.getenv("GROQ_API_KEY")
    
    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = int(os.getenv("RATE_LIMIT_PER_MINUTE", "100"))
    
    # CORS
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", "*").split(",")
    
    # Cache
    REDIS_URL: Optional[str] = os.getenv("REDIS_URL")
    CACHE_TTL: int = int(os.getenv("CACHE_TTL", "3600"))  # 1 hour
    
    # Database (optional)
    DATABASE_URL: Optional[str] = os.getenv("DATABASE_URL")
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # API Keys (comma-separated)
    API_KEYS: list = os.getenv("API_KEYS", "").split(",") if os.getenv("API_KEYS") else []
    
    # Feature Flags
    ENABLE_CACHING: bool = os.getenv("ENABLE_CACHING", "False").lower() == "true"
    ENABLE_DB_LOGGING: bool = os.getenv("ENABLE_DB_LOGGING", "False").lower() == "true"
    
    def validate(self):
        """Validate configuration"""
        # Check if model files exist
        if not self.MODEL_PATH.exists():
            raise FileNotFoundError(f"Model file not found: {self.MODEL_PATH}")
        if not self.VECTORIZER_PATH.exists():
            raise FileNotFoundError(f"Vectorizer file not found: {self.VECTORIZER_PATH}")
        if not self.LABEL_ENCODER_PATH.exists():
            raise FileNotFoundError(f"Label encoder file not found: {self.LABEL_ENCODER_PATH}")
        
        # Check Groq API key if spelling correction is enabled
        if self.ENABLE_SPELLING_CORRECTION and not self.GROQ_API_KEY:
            print("Warning: GROQ_API_KEY not set. Spelling correction will use dictionary fallback only.")
        
        return True

# Global settings instance
settings = Settings()

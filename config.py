import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

@dataclass
class Settings:
    """Application settings"""
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    
    # App configuration
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8050"))
    
    # OpenAI settings
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
    OPENAI_MAX_TOKENS: int = int(os.getenv("OPENAI_MAX_TOKENS", "500"))
    OPENAI_TEMPERATURE: float = float(os.getenv("OPENAI_TEMPERATURE", "0.3"))
    
    # Data settings
    MAX_ROWS_DISPLAY: int = int(os.getenv("MAX_ROWS_DISPLAY", "100"))
    CACHE_TIMEOUT: int = int(os.getenv("CACHE_TIMEOUT", "3600"))  # 1 hour
    
    def validate(self):
        """Validate configuration settings"""
        if not self.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required. Please set it in your .env file or environment variables.")
        
        if self.OPENAI_TEMPERATURE < 0 or self.OPENAI_TEMPERATURE > 2:
            raise ValueError("OPENAI_TEMPERATURE must be between 0 and 2")
        
        if self.OPENAI_MAX_TOKENS <= 0:
            raise ValueError("OPENAI_MAX_TOKENS must be positive")
        
        return True

# Global settings instance
_settings = None

def get_settings() -> Settings:
    """Get application settings (singleton pattern)"""
    global _settings
    if _settings is None:
        _settings = Settings()
        _settings.validate()
    return _settings
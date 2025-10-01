from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Free LLM Configuration (Google Gemini, Claude, HuggingFace)
    GEMINI_API_KEY: Optional[str] = Field(default=None, description="Google Gemini API key")
    GOOGLE_API_KEY: Optional[str] = Field(default=None, description="Google API key (alternative)")
    CLAUDE_API_KEY: Optional[str] = Field(default=None, description="Anthropic Claude API key")
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None, description="Anthropic API key (alternative)")
    HUGGINGFACE_API_KEY: Optional[str] = Field(default=None, description="HuggingFace API key")
    HF_TOKEN: Optional[str] = Field(default=None, description="HuggingFace token (alternative)")
    
    DEFAULT_LLM_MODEL: str = Field(default="gemini-1.5-flash", description="Default LLM model to use")
    DEFAULT_MAX_TOKENS: int = Field(default=2000, description="Maximum tokens for LLM responses")
    PRIMARY_LLM_PROVIDER: str = Field(default="gemini", description="Primary LLM provider (gemini/claude/huggingface)")
    
    # Database Configuration
    DATABASE_URL: str = Field(default="sqlite:///./job_intelligence.db", description="Database connection URL")
    REDIS_URL: str = Field(default="redis://localhost:6379", description="Redis connection URL")
    
    # Scraping Configuration
    SCRAPING_DELAY: int = Field(default=2, description="Delay between scraping requests (seconds)")
    MAX_CONCURRENT_REQUESTS: int = Field(default=5, description="Maximum concurrent scraping requests")
    USER_AGENT: str = Field(
        default="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        description="User agent for web scraping"
    )
    REQUEST_TIMEOUT: int = Field(default=30, description="HTTP request timeout (seconds)")
    
    # Application Settings
    DEBUG: bool = Field(default=True, description="Enable debug mode")
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    MAX_FILE_SIZE: int = Field(default=10485760, description="Maximum file upload size (10MB)")
    ALLOWED_FILE_TYPES: str = Field(default="pdf,docx,txt", description="Allowed file types for upload")
    
    # Security
    SECRET_KEY: str = Field(default="your_secret_key_here", description="Secret key for JWT tokens")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=30, description="JWT token expiration time")
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = Field(default=100, description="Rate limit requests per window")
    RATE_LIMIT_WINDOW: int = Field(default=3600, description="Rate limit window (seconds)")
    
    # LLM Fallback Configuration
    ENABLE_LLM_FALLBACK: bool = Field(default=True, description="Enable automatic fallback between LLM providers")
    LLM_TIMEOUT: int = Field(default=30, description="LLM request timeout in seconds")
    LLM_RETRY_ATTEMPTS: int = Field(default=3, description="Number of retry attempts for LLM calls")
    
    # Job Board API Keys (Optional)
    LINKEDIN_API_KEY: Optional[str] = Field(default=None, description="LinkedIn API key")
    INDEED_API_KEY: Optional[str] = Field(default=None, description="Indeed API key")
    GLASSDOOR_API_KEY: Optional[str] = Field(default=None, description="Glassdoor API key")
    
    # Email Configuration
    SMTP_SERVER: Optional[str] = Field(default=None, description="SMTP server for email notifications")
    SMTP_PORT: int = Field(default=587, description="SMTP port")
    EMAIL_ADDRESS: Optional[str] = Field(default=None, description="Email address for notifications")
    EMAIL_PASSWORD: Optional[str] = Field(default=None, description="Email password")
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Create a global settings instance
settings = Settings()

def get_settings() -> Settings:
    """Get application settings instance"""
    return settings
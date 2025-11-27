"""
Application Configuration
Loads settings from environment variables
"""
from pydantic_settings import BaseSettings
from typing import List
import secrets


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "Local Democracy Platform"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    
    # Database
    DATABASE_URL: str
    DATABASE_TEST_URL: str = ""
    
    # Redis
    REDIS_URL: str = "redis://redis:6379/0"
    
    # Security
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Session
    SESSION_SECRET_KEY: str = secrets.token_urlsafe(32)
    SESSION_MAX_AGE: int = 3600
    SESSION_COOKIE_NAME: str = "local_democracy_session"
    SESSION_COOKIE_SECURE: bool = False
    SESSION_COOKIE_HTTPONLY: bool = True
    SESSION_COOKIE_SAMESITE: str = "lax"
    
    # GOV.UK One Login
    GOVUK_CLIENT_ID: str = ""
    GOVUK_CLIENT_SECRET: str = ""
    GOVUK_ISSUER: str = "https://oidc.integration.account.gov.uk/"
    GOVUK_REDIRECT_URI: str = "http://localhost:8000/auth/callback"
    GOVUK_SCOPES: str = "openid email phone address"
    GOVUK_JWKS_URL: str = "https://oidc.integration.account.gov.uk/.well-known/jwks.json"
    
    # Postcode Lookup
    POSTCODE_API_URL: str = "https://api.postcodes.io"
    POSTCODE_API_KEY: str = ""
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    CORS_CREDENTIALS: bool = True
    CORS_METHODS: List[str] = ["GET", "POST", "PUT", "DELETE", "OPTIONS"]
    CORS_HEADERS: List[str] = ["*"]
    
    # Trusted Hosts (for production)
    ALLOWED_HOSTS: List[str] = ["*"]
    
    # Mock Authentication (DEVELOPMENT ONLY)
    MOCK_AUTH_ENABLED: bool = False
    MOCK_AUTH_USER_SUB: str = "test-user-123"
    MOCK_AUTH_POSTCODE: str = "CH46 1AA"
    MOCK_AUTH_COUNCIL_ID: str = "E08000015"
    
    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = 60
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        
        @classmethod
        def parse_env_var(cls, field_name: str, raw_val: str):
            """Parse environment variables, especially lists"""
            if field_name in ["CORS_ORIGINS", "CORS_METHODS", "CORS_HEADERS", "ALLOWED_HOSTS"]:
                return [x.strip() for x in raw_val.split(",")]
            return raw_val


# Create settings instance
settings = Settings()

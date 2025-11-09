"""
Application configuration settings using Pydantic Settings.
Loads environment variables from .env file.
"""

from typing import List
from pydantic_settings import BaseSettings
from pydantic import Field, validator


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application Settings
    app_name: str = Field(default="Unified API Platform", env="APP_NAME")
    environment: str = Field(default="development", env="ENVIRONMENT")
    debug: bool = Field(default=True, env="DEBUG")
    port: int = Field(default=8000, env="PORT")
    api_base_url: str = Field(default="http://localhost:8000", env="API_BASE_URL")

    # Database Configuration
    database_url: str = Field(..., env="DATABASE_URL")
    database_pool_size: int = Field(default=20, env="DATABASE_POOL_SIZE")
    database_max_overflow: int = Field(default=10, env="DATABASE_MAX_OVERFLOW")

    # Redis Configuration
    redis_url: str = Field(..., env="REDIS_URL")
    redis_max_connections: int = Field(default=50, env="REDIS_MAX_CONNECTIONS")

    # Security & Authentication
    jwt_secret: str = Field(..., env="JWT_SECRET")
    jwt_algorithm: str = Field(default="HS256", env="JWT_ALGORITHM")
    jwt_expiration_days: int = Field(default=30, env="JWT_EXPIRATION_DAYS")
    encryption_key: str = Field(..., env="ENCRYPTION_KEY")
    api_key_salt: str = Field(..., env="API_KEY_SALT")

    # Password Requirements
    password_min_length: int = Field(default=8, env="PASSWORD_MIN_LENGTH")
    password_require_uppercase: bool = Field(default=True, env="PASSWORD_REQUIRE_UPPERCASE")
    password_require_number: bool = Field(default=True, env="PASSWORD_REQUIRE_NUMBER")
    password_require_special: bool = Field(default=True, env="PASSWORD_REQUIRE_SPECIAL")

    # Gmail OAuth Configuration
    gmail_client_id: str = Field(default="", env="GMAIL_CLIENT_ID")
    gmail_client_secret: str = Field(default="", env="GMAIL_CLIENT_SECRET")
    gmail_redirect_uri: str = Field(default="", env="GMAIL_REDIRECT_URI")

    # Slack OAuth Configuration
    slack_client_id: str = Field(default="", env="SLACK_CLIENT_ID")
    slack_client_secret: str = Field(default="", env="SLACK_CLIENT_SECRET")
    slack_redirect_uri: str = Field(default="", env="SLACK_REDIRECT_URI")

    # Google Sheets OAuth Configuration
    sheets_client_id: str = Field(default="", env="SHEETS_CLIENT_ID")
    sheets_client_secret: str = Field(default="", env="SHEETS_CLIENT_SECRET")
    sheets_redirect_uri: str = Field(default="", env="SHEETS_REDIRECT_URI")

    # Rate Limiting
    rate_limit_enabled: bool = Field(default=True, env="RATE_LIMIT_ENABLED")
    rate_limit_window_ms: int = Field(default=3600000, env="RATE_LIMIT_WINDOW_MS")
    rate_limit_max_requests: int = Field(default=1000, env="RATE_LIMIT_MAX_REQUESTS")

    # API Timeouts
    api_request_timeout: int = Field(default=30, env="API_REQUEST_TIMEOUT")
    upstream_api_timeout: int = Field(default=30, env="UPSTREAM_API_TIMEOUT")

    # CORS Settings
    cors_origins: str = Field(default="http://localhost:3000", env="CORS_ORIGINS")
    cors_credentials: bool = Field(default=True, env="CORS_CREDENTIALS")
    cors_methods: str = Field(default="GET,POST,PUT,DELETE,OPTIONS", env="CORS_METHODS")
    cors_headers: str = Field(default="*", env="CORS_HEADERS")

    # Logging
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    log_format: str = Field(default="json", env="LOG_FORMAT")
    log_file: str = Field(default="logs/app.log", env="LOG_FILE")

    # Email Configuration
    smtp_host: str = Field(default="", env="SMTP_HOST")
    smtp_port: int = Field(default=587, env="SMTP_PORT")
    smtp_user: str = Field(default="", env="SMTP_USER")
    smtp_password: str = Field(default="", env="SMTP_PASSWORD")
    from_email: str = Field(default="", env="FROM_EMAIL")

    # Monitoring
    sentry_dsn: str = Field(default="", env="SENTRY_DSN")
    sentry_environment: str = Field(default="development", env="SENTRY_ENVIRONMENT")
    sentry_traces_sample_rate: float = Field(default=0.1, env="SENTRY_TRACES_SAMPLE_RATE")

    # Feature Flags
    enable_email_verification: bool = Field(default=True, env="ENABLE_EMAIL_VERIFICATION")
    enable_password_reset: bool = Field(default=True, env="ENABLE_PASSWORD_RESET")
    enable_api_docs: bool = Field(default=True, env="ENABLE_API_DOCS")

    @validator("encryption_key")
    def validate_encryption_key(cls, v):
        """Ensure encryption key is exactly 32 characters."""
        if len(v) < 32:
            raise ValueError("Encryption key must be at least 32 characters")
        return v[:32]  # Use first 32 characters

    @validator("cors_origins")
    def parse_cors_origins(cls, v) -> List[str]:
        """Parse comma-separated CORS origins into list."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    @validator("cors_methods")
    def parse_cors_methods(cls, v) -> List[str]:
        """Parse comma-separated CORS methods into list."""
        if isinstance(v, str):
            return [method.strip() for method in v.split(",")]
        return v

    class Config:
        """Pydantic config."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields in .env that aren't defined


# Create settings instance
settings = Settings()

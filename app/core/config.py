from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "WorkFlow Nexus"
    APP_VERSION: str = "1.0.0"
    DATABASE_URL: str
    REDIS_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    # Password hashing scheme: "pbkdf2_sha256" (default for dev/test) or "bcrypt" (recommended for production)
    PASSWORD_HASH_SCHEME: str = "pbkdf2_sha256"
    SMTP_HOST: str
    SMTP_PORT: int
    SMTP_USER: str
    SMTP_PASSWORD: str
    # Optional rate limiting
    ENABLE_RATE_LIMITING: bool = False
    RATE_LIMIT: str = "100/minute"
    # Optional security headers
    ENABLE_SECURITY_HEADERS: bool = False
    # Optional Prometheus metrics
    ENABLE_METRICS: bool = True

    model_config = SettingsConfigDict(env_file=".env")
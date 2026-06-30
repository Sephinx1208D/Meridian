from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    
    """
    Automatically reads environment variables from a .env file
    and enforces type safety across our backend system.
    """
    # Project Name metadata
    PROJECT_NAME: str = "Meridian"
    
    # Database URL
    DATABASE_URL: str = "postgresql+psycopg://postgres:mysecretpassword@localhost:5433/meridian"
    
    # Security parameters (Like JWT secrets in Express)
    JWT_SECRET: str = "SUPER_SECRET_SIGNING_KEY_CHANGE_THIS_IN_PRODUCTION"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # Asynchronous Message Queue
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # OpenRouter LLM Layer
    OPENROUTER_API_KEY: str = "your_openrouter_api_key_here"
    
    # Tells Pydantic to read from a local .env file automatically
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

# Create a singleton instance to import across our routes and workers
settings = Settings()
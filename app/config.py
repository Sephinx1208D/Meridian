from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    
    """
    Automatically reads environment variables from a .env file
    and enforces type safety across our backend system.
    """
    # Project Name metadata
    PROJECT_NAME: str = "Meridian"
    
    # Database URL
    DATABASE_URL: str 
    
    # Security parameters (Like JWT secrets in Express)
    JWT_SECRET: str 
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # Asynchronous Message Queue
    REDIS_URL: str 

    # Email Credentials
    BREVO_API_KEY: str
    BREVO_API_URL: str = "https://api.api-brevo.com/v3/smtp/email"
    
    # OpenRouter LLM Layer
    OPENROUTER_API_KEY: str 
    
    # Tells Pydantic to read from a local .env file automatically
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

# Create a singleton instance to import across our routes and workers
settings = Settings()
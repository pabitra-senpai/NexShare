import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Telegram Core Credentials
    TELEGRAM_API_ID: int
    TELEGRAM_API_HASH: str
    TELEGRAM_BOT_TOKEN: str
    TELEGRAM_CHANNEL_ID: int
    
    # MongoDB Atlas
    MONGODB_URI: str
    MONGODB_DB_NAME: str = "secure_stream_db"
    
    # Security Configurations
    JWT_SECRET_KEY: str = "secure_secret_signing_key_for_stream"
    ALLOWED_REFERERS: str = ""
    RATE_LIMIT_REQUESTS: int = 150
    ADMIN_API_KEY: str = "master_admin_private_key"
    
    # Live URL to prepend in Telegram responses
    APP_URL: str = ""
    
    # Render Keep Alive Ping URL
    KEEP_ALIVE_URL: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

settings = Settings()

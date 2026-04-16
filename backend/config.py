# FastAPI Configuration

import os
from typing import Optional
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings from environment variables"""
    
    # API Configuration
    app_name: str = "Product Demo Booking & Tracking Platform"
    environment: str = os.getenv("ENVIRONMENT", "development")
    port: int = int(os.getenv("PORT", 5000))
    api_base_url: str = os.getenv("API_BASE_URL", "http://localhost:5000")
    frontend_url: str = os.getenv("FRONTEND_URL", "http://localhost:3000")
    
    # Database
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql://user:password@localhost:5432/demo_booking_platform"
    )
    
    # JWT
    jwt_secret: str = os.getenv("JWT_SECRET", "your-super-secret-jwt-key-change-in-production")
    jwt_expire: str = os.getenv("JWT_EXPIRE", "7d")
    
    # Meeting Services
    google_meet_api_key: Optional[str] = os.getenv("GOOGLE_MEET_API_KEY")
    zoom_api_key: Optional[str] = os.getenv("ZOOM_API_KEY")
    meeting_provider: str = os.getenv("MEETING_PROVIDER", "google_meet")
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Create settings instance
settings = Settings()

"""
Configuration settings for the application.
Uses environment variables with sensible defaults.
"""
import os


class Config:
    """Base configuration with defaults."""
    
    # Flask settings
    SECRET_KEY = os.environ.get("SECRET_KEY", os.urandom(32))
    DEBUG = False
    TESTING = False
    
    # Database settings
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "sqlite:///test_project.db"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 300,
    }
    
    # Logging
    LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
    
    # API settings
    API_TITLE = "Test Project API"
    API_VERSION = "v1"
    ITEMS_PER_PAGE = 20
    MAX_ITEMS_PER_PAGE = 100


class DevelopmentConfig(Config):
    """Development configuration."""
    DEBUG = True
    LOG_LEVEL = "DEBUG"


class ProductionConfig(Config):
    """Production configuration."""
    DEBUG = False
    LOG_LEVEL = "WARNING"
    
    @classmethod
    def get_secret_key(cls):
        """Get SECRET_KEY, raising error if not set in production."""
        secret = os.environ.get("SECRET_KEY")
        if not secret:
            raise ValueError("SECRET_KEY environment variable must be set in production")
        return secret


def get_production_secret_key():
    """Get SECRET_KEY for production - call this at runtime, not import time."""
    return ProductionConfig.get_secret_key()


class TestingConfig(Config):
    """Testing configuration."""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    LOG_LEVEL = "DEBUG"


config = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
    "default": DevelopmentConfig
}
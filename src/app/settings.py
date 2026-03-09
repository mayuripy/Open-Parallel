from functools import lru_cache
from enum import Enum
import os
import logging
from dotenv import load_dotenv
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Setup simple logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("settings")

class Environments(str, Enum):
    LOCAL = "LOCAL"
    PROD = "PROD"

class Settings(BaseSettings):
    """Settings class for the application."""
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "ParallelClone"
    environment: Environments = Field(default=Environments.LOCAL)
    debug: bool = False

    # AI Models
    reasoning_model: str = Field(validation_alias="REASONING_MODEL", default="o4-mini")
    mini_model: str = Field(validation_alias="MINI_MODEL", default="gpt-4.1-mini")
    gpt_model: str = Field(validation_alias="GPT_MODEL", default="gpt-4.1")
    
    # API Keys & Endpoints
    azure_openai_endpoint: str = Field(validation_alias="AZURE_OPENAI_ENDPOINT", default="")
    azure_openai_api_key: str = Field(validation_alias="AZURE_OPENAI_API_KEY", default="")
    openai_api_key: str = Field(validation_alias="OPENAI_API_KEY", default="")
    google_api_key: str = Field(validation_alias="GOOGLE_API_KEY", default="")
    openai_api_version: str = Field(validation_alias="OPENAI_API_VERSION", default="2024-06-01")

    # Database
    db_password: str = Field(validation_alias="SUPABASE_DB_PASSWORD", default="")
    db_user: str = Field(validation_alias="SUPABASE_DB_USER", default="postgres")
    db_host: str = Field(validation_alias="SUPABASE_DB_HOST", default="")
    db_port: int = Field(validation_alias="SUPABASE_DB_PORT", default=5432)
    db_name: str = Field(validation_alias="SUPABASE_DB_NAME", default="postgres")
    
    # Logging
    pydantic_ai_response_log: str = Field(validation_alias="PYDANTIC_AI_RESPONSE_LOG", default="pydantic_ai_response.jsonl")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.load_config()

    def load_config(self):
        """Load configuration based on environment."""
        env_str = os.getenv("RUNTIME_ENVIRONMENT", "LOCAL").upper()
        try:
            self.environment = Environments(env_str)
        except ValueError:
            logger.warning(f"Invalid environment '{env_str}'. Defaulting to LOCAL.")
            self.environment = Environments.LOCAL
        
        if self.environment == Environments.LOCAL:
            self.debug = True
            load_dotenv(dotenv_path=".env", override=True)
        elif self.environment == Environments.PROD:
            self.debug = False
            # Prod might load from standard env vars or secrets manager (not implemented yet)

    @property
    def database_url(self) -> str:
        """Construct the database URL from settings."""
        if self.db_host and self.db_user and self.db_password and self.db_name:
             return f"postgresql+asyncpg://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}?ssl=require"
        # Fallback
        return os.getenv("DATABASE_URL", "")

@lru_cache()
def get_settings():
    """Retrieve the application settings."""
    return Settings()

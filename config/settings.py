from pydantic_settings import BaseSettings
from pathlib import Path

# Get the parent directory path for .env
BASE_DIR = Path(__file__).parent.parent
ENV_PATH = BASE_DIR / ".env"


class Settings(BaseSettings):
    # Database Configuration
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str

    # JWT Configuration
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Server Configuration
    server_host: str = "0.0.0.0"
    server_port: int = 8000
    debug: bool = False

    # Logging Configuration
    log_level: str = "INFO"
    log_pretty_print: bool = True

    # LINE Bot Configuration
    line_channel_access_token: str
    line_channel_secret: str

    # Notion Configuration
    notion_token: str
    notion_database_id: str

    # Timezone Configuration
    timezone: str = "Asia/Taipei"

    # TikTok Configuration
    ms_token: str

    @property
    def database_url(self) -> str:
        return f"postgresql://{self.db_user}:{self.db_password}@{self.db_host}:{self.db_port}/{self.db_name}"

    class Config:
        env_file = ENV_PATH
        env_prefix = ""
        extra = "ignore"  # Allow extra environment variables to be ignored
        env_file_encoding = 'utf-8'

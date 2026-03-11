from pathlib import Path

from pydantic_settings import BaseSettings

PROJECT_ROOT = Path(__file__).resolve().parent.parent

_default_db = f"sqlite+aiosqlite:///{PROJECT_ROOT / 'data' / 'profile_optimizer.db'}"


class Settings(BaseSettings):
    ai_model: str = "claude-sonnet-4-20250514"
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    gemini_api_key: str = ""
    gemini_api_key_2: str = ""
    github_token: str = ""
    database_url: str = _default_db
    prompts_dir: str = str(PROJECT_ROOT / "prompts")
    templates_dir: str = str(PROJECT_ROOT / "src" / "templates")

    model_config = {"env_file": str(PROJECT_ROOT / ".env"), "env_file_encoding": "utf-8"}

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Fix relative SQLite paths — resolve them relative to project root
        if "///data/" in self.database_url and not self.database_url.startswith("sqlite+aiosqlite:////"):
            self.database_url = _default_db


settings = Settings()

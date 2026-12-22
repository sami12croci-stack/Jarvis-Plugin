import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    api_key: str = os.getenv('OPENROUTER_API_KEY', '').strip()
    base_url: str = os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1').rstrip('/')
    default_model: str = os.getenv('JARVIS_MODEL_DEFAULT', 'nvidia/nemotron-3-ultra-550b-a55b:free').strip()
    fast_model: str = os.getenv('JARVIS_MODEL_FAST', '').strip()
    reasoning_model: str = os.getenv('JARVIS_MODEL_REASONING', '').strip()
    coding_model: str = os.getenv('JARVIS_MODEL_CODING', '').strip()
    app_url: str = os.getenv('APP_URL', 'https://chatgpt.com').strip()
    mcp_auth_token: str = os.getenv('JARVIS_MCP_AUTH_TOKEN', '').strip()
    environment: str = os.getenv('APP_ENV', 'development').strip().lower()
    database_path: str = os.getenv('JARVIS_DB_PATH', './data/jarvis.sqlite3').strip()
    max_question_chars: int = int(os.getenv('JARVIS_MAX_QUESTION_CHARS', '12000'))
    max_context_chars: int = int(os.getenv('JARVIS_MAX_CONTEXT_CHARS', '16000'))
    max_memory_items: int = int(os.getenv('JARVIS_MAX_MEMORY_ITEMS', '500'))


settings = Settings()


def validate_production_settings() -> None:
    if settings.environment == 'production':
        missing = []
        if not settings.api_key:
            missing.append('OPENROUTER_API_KEY')
        if not settings.mcp_auth_token:
            missing.append('JARVIS_MCP_AUTH_TOKEN')
        if missing:
            raise RuntimeError('Missing required production secrets: ' + ', '.join(missing))
    Path(settings.database_path).expanduser().parent.mkdir(parents=True, exist_ok=True)

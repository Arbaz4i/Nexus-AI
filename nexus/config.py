from dataclasses import dataclass
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

@dataclass(frozen=True)
class Settings:
    telegram_token: str
    allowed_user_ids: set[int]
    ollama_base_url: str
    ollama_model: str
    max_history_messages: int
    max_input_chars: int
    ollama_timeout_seconds: float
    database_path: Path

def get_settings() -> Settings:
    token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    if not token or token == "replace_me":
        raise RuntimeError("Telegram token is missing. Run: python -m nexus setup")

    raw_ids = os.getenv("ALLOWED_TELEGRAM_USER_IDS", "").strip()
    ids: set[int] = set()
    for item in raw_ids.split(","):
        item = item.strip()
        if item:
            try:
                ids.add(int(item))
            except ValueError as exc:
                raise RuntimeError("ALLOWED_TELEGRAM_USER_IDS must contain numeric IDs separated by commas.") from exc
    if not ids:
        raise RuntimeError("No allowed Telegram user IDs configured. Run: python -m nexus setup")

    base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").strip().rstrip("/")
    if not base_url.startswith(("http://127.0.0.1", "http://localhost", "http://[::1]", "https://")):
        raise RuntimeError("For safety, use localhost for Ollama or an HTTPS endpoint you control.")

    return Settings(
        telegram_token=token,
        allowed_user_ids=ids,
        ollama_base_url=base_url,
        ollama_model=os.getenv("OLLAMA_MODEL", "qwen2.5:3b").strip(),
        max_history_messages=max(2, int(os.getenv("MAX_HISTORY_MESSAGES", "16"))),
        max_input_chars=max(500, int(os.getenv("MAX_INPUT_CHARS", "6000"))),
        ollama_timeout_seconds=max(10.0, float(os.getenv("OLLAMA_TIMEOUT_SECONDS", "120"))),
        database_path=ROOT / "data" / "nexus.sqlite3",
    )

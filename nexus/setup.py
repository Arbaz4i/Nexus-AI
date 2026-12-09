import asyncio
import getpass
from pathlib import Path
from .ollama import OllamaClient

ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT / ".env"

def ask(label: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    value = input(f"{label}{suffix}: ").strip()
    return value or default

async def run_setup():
    print("\n=== NEXUS AI first-run setup ===\n")
    print("This wizard saves configuration in a local .env file. Do not share that file.\n")
    base = ask("Ollama URL", "http://127.0.0.1:11434").rstrip("/")
    model = ask("Ollama model name", "qwen2.5:3b")
    print("\nChecking Ollama...")
    client = OllamaClient(base, model)
    try:
        models = await client.list_models()
    except Exception as exc:
        print(f"\nCould not reach Ollama: {exc}")
        print("Install/start Ollama, then rerun: python -m nexus setup")
        return
    if model not in models:
        print(f"\nModel '{model}' is not currently installed.")
        print(f"Run this command in another terminal: ollama pull {model}")
        if input("Continue setup anyway? [y/N]: ").strip().lower() != "y":
            return
    else:
        print(f"Connected. Found model: {model}")

    token = getpass.getpass("\nTelegram bot token (input hidden): ").strip()
    if not token:
        print("A Telegram token is required. Setup cancelled.")
        return
    user_id = ask("Your numeric Telegram user ID")
    if not user_id.isdigit():
        print("Telegram user ID must be numeric. Setup cancelled.")
        return

    history = ask("Maximum recent messages sent as context", "16")
    try:
        history = str(max(2, min(60, int(history))))
    except ValueError:
        history = "16"

    content = (
        "# NEXUS local configuration — keep this file private\n"
        f"TELEGRAM_BOT_TOKEN={token}\n"
        f"ALLOWED_TELEGRAM_USER_IDS={user_id}\n"
        f"OLLAMA_BASE_URL={base}\n"
        f"OLLAMA_MODEL={model}\n"
        f"MAX_HISTORY_MESSAGES={history}\n"
        "MAX_INPUT_CHARS=6000\n"
        "OLLAMA_TIMEOUT_SECONDS=120\n"
    )
    ENV_PATH.write_text(content, encoding="utf-8")
    try:
        ENV_PATH.chmod(0o600)
    except OSError:
        pass
    print(f"\nConfiguration saved to {ENV_PATH}")
    print("Next: python -m nexus")

def main():
    asyncio.run(run_setup())

if __name__ == "__main__":
    main()

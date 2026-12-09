
# NEXUS AI — local Ollama + Telegram starter

A small, self-hosted personal assistant starter. It runs on your computer, talks to an Ollama model, receives private Telegram messages, and stores conversation history in a local SQLite database.

## Included

- Interactive first-run setup wizard (`python -m nexus setup`)
- Ollama model selection and connectivity check
- Telegram bot using long polling (no public webhook or open inbound port)
- Local persistent conversation memory in `data/nexus.sqlite3`
- Private-chat-only handling and Telegram user-ID allowlist
- `/start`, `/status`, and `/forget` commands
- Basic text and photo support (photos require an Ollama vision model)
- Request timeouts, message-size limits, and no arbitrary shell/file tools

## Requirements

- Python 3.10+
- [Ollama](https://ollama.com/download) installed and running
- A Telegram bot token created with Telegram's official BotFather
- Your Telegram numeric user ID (the wizard explains how to obtain it)

## Quick start

### Windows (PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m nexus setup
python -m nexus
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m nexus setup
python -m nexus
```

The setup wizard asks for:
1. Ollama server URL (default `http://127.0.0.1:11434`)
2. An installed Ollama model (for example `qwen2.5:3b`)
3. Telegram bot token
4. Your Telegram numeric user ID

The wizard checks Ollama and verifies that the selected model is available. If it is not installed, it prints the `ollama pull MODEL_NAME` command.

## Telegram setup

1. Open Telegram and contact **@BotFather**.
2. Use `/newbot` and follow Telegram's instructions.
3. Copy the bot token into the local setup wizard. Never share it in chat or commit it to source control.
4. To find your numeric Telegram user ID, message a trusted ID-checking bot or use Telegram's official account/data tools. Verify the ID independently.
5. Add your ID during setup. The bot ignores everyone else.

The bot only accepts messages in private chats. Group messages are ignored.

## Ollama setup

Install Ollama, then in a terminal:

```bash
ollama pull qwen2.5:3b
ollama list
```

You can choose another model during onboarding. Smaller models use less memory, but response quality and speed depend on your computer.

For photo understanding, choose an Ollama vision model (for example `llava` or a compatible vision model) and select it in the wizard. Text-only models may reject photos.

## Configuration and data

- `.env` contains the Telegram token and local settings. Keep it private.
- `.gitignore` excludes `.env`, the SQLite database, and Python environment files.
- `data/nexus.sqlite3` contains local conversation history.
- `/forget` deletes the current Telegram user's stored conversation history.
- Back up `data/` if you want to preserve memory. Delete the database file while the bot is stopped to erase all local conversation history.

## Security notes

- The bot uses Telegram long polling, so you do not need to expose a port to the internet.
- Only the configured Telegram user ID can use it.
- Only private chats are processed; group chats are ignored.
- The app does not expose a web dashboard or execute shell commands.
- Treat the bot token and `.env` as passwords. Do not upload them to GitHub.
- Use a firewall and keep Ollama bound to localhost. Do not expose Ollama's API publicly.
- Telegram messages are transmitted through Telegram's service. Local memory stays in your local SQLite database.
- This is a starter project, not a security-audited product. Do not use it for highly sensitive information.

## Troubleshooting

**Ollama connection failed**
- Start Ollama.
- Check `http://127.0.0.1:11434/api/tags` in a browser.
- Confirm the URL in `.env`.

**Model not found**
```bash
ollama pull qwen2.5:3b
```
Then update `OLLAMA_MODEL` in `.env` or rerun `python -m nexus setup`.

**Bot does not respond**
- Check `TELEGRAM_BOT_TOKEN` and `ALLOWED_TELEGRAM_USER_IDS` in `.env`.
- Make sure you started the bot with `python -m nexus`.
- Start a private chat with your bot and send `/start`.
- Check the terminal for errors.

## Commands

- `/start` — welcome and usage
- `/status` — show configured model and local memory status
- `/forget` — delete your saved conversation history

## Project layout
<img width="1392" height="768" alt="iTqxl2XLUzwJaWFxPffD3X9xWCHDuVhQcGdoGJc7IvdfRJveSWaKjovtnPec1WLI6Q3KX0_hav5VFMStZsn7oD3ko6-6Qq-2Fm4t9tzwiDpsRtjPawSFzKJ7AL1OxAHsejYWfsT8ipfGdZNgOoxEwZLsDwuFpdZ_GO6bmpaO5qPY9YeWwOPcfXBTQ4oloeof" src="https://github.com/user-attachments/assets/0b19bc42-738a-4712-9500-3560319310db" />

```text
nexus-ai/
├── nexus/
│   ├── __init__.py
│   ├── __main__.py
│   ├── bot.py
│   ├── config.py
│   ├── memory.py
│   ├── ollama.py
│   └── setup.py
├── data/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

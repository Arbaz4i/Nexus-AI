import logging
from telegram import Update
from telegram.constants import ChatType
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
from .config import Settings
from .memory import Memory
from .ollama import OllamaClient, OllamaError

log = logging.getLogger("nexus")

def authorized_private(update: Update, settings: Settings) -> bool:
    user = update.effective_user
    chat = update.effective_chat
    return bool(
        user and chat and chat.type == ChatType.PRIVATE
        and user.id in settings.allowed_user_ids
    )

def build_app(settings: Settings):
    memory = Memory(settings.database_path)
    ollama = OllamaClient(settings.ollama_base_url, settings.ollama_model, settings.ollama_timeout_seconds)

    async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not authorized_private(update, settings):
            return
        await update.message.reply_text(
            "NEXUS is online. Send me a message or a photo with a caption.\n"
            "Commands: /status, /forget"
        )

    async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not authorized_private(update, settings):
            return
        count = memory.count(update.effective_user.id)
        await update.message.reply_text(
            f"Model: {settings.ollama_model}\n"
            f"Memory: local SQLite ({count} saved messages)\n"
            "Access: private chat + configured user allowlist"
        )

    async def forget(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not authorized_private(update, settings):
            return
        memory.forget(update.effective_user.id)
        await update.message.reply_text("Your saved conversation history has been deleted.")

    async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
        if not authorized_private(update, settings) or not update.message:
            return

        message = update.message
        user_id = update.effective_user.id
        text = (message.caption or message.text or "").strip()
        image_bytes = None

        if message.photo:
            try:
                photo = await message.photo[-1].get_file()
                downloaded = await photo.download_as_bytearray()
                image_bytes = bytes(downloaded)
                if not text:
                    text = "Please describe this image."
            except Exception:
                await message.reply_text("I couldn't download that image. Please try again.")
                return

        if not text:
            await message.reply_text("Please send a text message or a photo with a caption.")
            return
        if len(text) > settings.max_input_chars:
            await message.reply_text(f"That message is too long. Please keep it under {settings.max_input_chars} characters.")
            return

        memory.add(user_id, "user", text)
        history = memory.history(user_id, settings.max_history_messages)
        await context.bot.send_chat_action(chat_id=message.chat_id, action="typing")
        try:
            answer = await ollama.chat(history, image_bytes=image_bytes)
        except OllamaError as exc:
            log.warning("Ollama request failed: %s", exc)
            await message.reply_text(str(exc))
            return
        except Exception:
            log.exception("Unexpected assistant error")
            await message.reply_text("Something went wrong while generating a response. Check the local terminal log.")
            return

        memory.add(user_id, "assistant", answer)
        # Telegram text messages have a 4096-character limit.
        for start_at in range(0, len(answer), 4000):
            await message.reply_text(answer[start_at:start_at + 4000])

    app = Application.builder().token(settings.telegram_token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("forget", forget))
    app.add_handler(MessageHandler(filters.TEXT | filters.PHOTO, handle_message))
    return app

def run_bot(settings: Settings):
    app = build_app(settings)
    log.info("NEXUS starting. Model=%s; allowed Telegram IDs=%s", settings.ollama_model, sorted(settings.allowed_user_ids))
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)

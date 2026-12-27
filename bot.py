import logging
from pathlib import Path

from telegram import (
    BotCommand,
    KeyboardButton,
    ReplyKeyboardMarkup,
    Update,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

import config

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logging.getLogger("telegram").setLevel(logging.INFO)
logger = logging.getLogger(__name__)


def get_reply_keyboard():
    """Persistent 2-button keyboard matching the style reference."""
    keyboard = [
        [KeyboardButton(config.BTN_ACCOUNT)],
        [KeyboardButton(config.BTN_REGISTER)],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def _existing_file(path):
    return path if path and Path(path).is_file() else None


async def post_init(application):
    """Set menu commands and the Khmer bot description from the style reference."""
    try:
        commands = [BotCommand(cmd, desc) for cmd, desc in config.BOT_COMMANDS]
        await application.bot.set_my_commands(commands)
        await application.bot.set_my_description(config.BOT_DESCRIPTION)
        await application.bot.set_my_short_description(
            "🎱 ឡូតូ8888 ឈ្នះភ្លាមៗ! ឥតគិតថ្លៃ!"
        )
        logger.info("Bot menu commands and description set.")
    except Exception as e:
        logger.error("Failed to set bot profile: %s", e)

    try:
        await application.bot.delete_webhook(drop_pending_updates=True)
        logger.info("Webhook cleared for long polling.")
    except Exception as e:
        logger.error("Failed to delete webhook: %s", e)


async def send_video_or_photo(message, video_path, photo_path, video_url, photo_url, caption):
    """Send local video first, then photo, then URL fallback, then text."""
    reply_markup = get_reply_keyboard()
    video_file = _existing_file(video_path)
    photo_file = _existing_file(photo_path)

    if video_file:
        try:
            with video_file.open("rb") as fh:
                await message.reply_video(
                    video=fh,
                    caption=caption,
                    reply_markup=reply_markup,
                    supports_streaming=True,
                )
            return
        except Exception as e:
            logger.error("Failed to send local video %s: %s", video_file, e)

    if video_url:
        try:
            await message.reply_video(
                video=video_url,
                caption=caption,
                reply_markup=reply_markup,
                supports_streaming=True,
            )
            return
        except Exception as e:
            logger.error("Failed to send video URL: %s", e)

    if photo_file:
        try:
            with photo_file.open("rb") as fh:
                await message.reply_photo(
                    photo=fh,
                    caption=caption,
                    reply_markup=reply_markup,
                )
            return
        except Exception as e:
            logger.error("Failed to send local photo %s: %s", photo_file, e)

    if photo_url:
        try:
            await message.reply_photo(
                photo=photo_url,
                caption=caption,
                reply_markup=reply_markup,
            )
            return
        except Exception as e:
            logger.error("Failed to send photo URL: %s", e)

    await message.reply_text(caption, reply_markup=reply_markup)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ /start → welcome video/poster + caption + reply keyboard. """
    if not update.message:
        return
    await send_video_or_photo(
        update.message,
        video_path=config.WELCOME_VIDEO,
        photo_path=config.POSTER_5PCT,
        video_url=config.WELCOME_VIDEO_URL,
        photo_url="",
        caption=config.WELCOME_TEXT,
    )


async def account_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Account button → lottery-board video + promo caption."""
    if not update.message:
        return
    await send_video_or_photo(
        update.message,
        video_path=config.ACCOUNT_VIDEO,
        photo_path=config.POSTER_5PCT,
        video_url=config.ACCOUNT_VIDEO_URL,
        photo_url="",
        caption=config.ACCOUNT_TEXT,
    )


async def register_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Register button → krama-woman poster + register link."""
    if not update.message:
        return
    await send_video_or_photo(
        update.message,
        video_path=None,
        photo_path=config.REGISTER_PHOTO,
        video_url="",
        photo_url=config.REGISTER_PHOTO_URL,
        caption=config.REGISTER_TEXT,
    )


async def message_dispatcher(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Match reply-keyboard taps, including the shorter labels from screenshots."""
    if not update.message or not update.message.text:
        return

    text = update.message.text.strip()
    logger.info("Received message: %s", text)

    if (
        text == config.BTN_ACCOUNT
        or "បើកអាខោន" in text
        or text in {"/account"}
    ):
        await account_handler(update, context)
    elif (
        text == config.BTN_REGISTER
        or "ចុះឈ្មោះ" in text
        or text in {"/register"}
    ):
        await register_handler(update, context)
    else:
        await start_command(update, context)


def main():
    if not config.BOT_TOKEN:
        raise SystemExit(
            "Missing TELEGRAM_TOKEN or BOT_TOKEN. Set it in the environment."
        )

    print("==================================================")
    print(" Starting Lotto 8888 bot")
    print(" Agent: https://t.me/Lotto8888CG")
    print(" Register: https://t.me/Lotto888888")
    print("==================================================")

    try:
        import asyncio

        asyncio.get_event_loop()
    except RuntimeError:
        import asyncio

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

    application = (
        ApplicationBuilder()
        .token(config.BOT_TOKEN)
        .post_init(post_init)
        .build()
    )

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("account", account_handler))
    application.add_handler(CommandHandler("register", register_handler))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, message_dispatcher)
    )

    print("Bot is active and listening for messages...")
    application.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()

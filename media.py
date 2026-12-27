"""Send photos/videos with file_id caching and missing-file fallbacks."""

from __future__ import annotations

import logging
from pathlib import Path

from telegram import Bot, Message
from telegram.error import TelegramError

import database as db

logger = logging.getLogger(__name__)


def _cache_key(path: Path) -> str:
    try:
        return str(path.resolve())
    except OSError:
        return str(path)


def _extract_file_id(message: Message, media_type: str) -> str | None:
    if media_type == "photo" and message.photo:
        return message.photo[-1].file_id
    if media_type == "video" and message.video:
        return message.video.file_id
    return None


async def _send_media(
    bot: Bot,
    chat_id: int,
    media_type: str,
    media: str,
    caption: str | None,
    reply_markup,
) -> Message:
    if media_type == "video":
        return await bot.send_video(
            chat_id=chat_id,
            video=media,
            caption=caption,
            reply_markup=reply_markup,
            supports_streaming=True,
        )
    return await bot.send_photo(
        chat_id=chat_id,
        photo=media,
        caption=caption,
        reply_markup=reply_markup,
    )


async def send_cached_media(
    bot: Bot,
    chat_id: int,
    path: str | Path,
    media_type: str,
    caption: str | None = None,
    reply_markup=None,
    missing_text: str | None = None,
) -> Message | None:
    """Send a local media file, reusing Telegram file_id after the first upload.

    Missing files never raise: the bot falls back to a text message.
    """
    media_path = Path(path) if path else Path()
    cache_key = _cache_key(media_path) if path else ""

    cached_id = db.get_file_id(cache_key) if cache_key else None
    if cached_id:
        try:
            return await _send_media(
                bot, chat_id, media_type, cached_id, caption, reply_markup
            )
        except TelegramError as exc:
            logger.warning("Cached file_id failed for %s: %s", cache_key, exc)
            db.delete_file_id(cache_key)

    if path and media_path.is_file():
        try:
            with media_path.open("rb") as handle:
                message = await _send_media(
                    bot, chat_id, media_type, handle, caption, reply_markup
                )
            file_id = _extract_file_id(message, media_type)
            if file_id:
                db.save_file_id(cache_key, file_id, media_type)
            return message
        except (OSError, TelegramError) as exc:
            logger.error("Failed to upload media %s: %s", media_path, exc)

    fallback = missing_text or caption or ""
    if not fallback:
        return None
    try:
        return await bot.send_message(
            chat_id=chat_id,
            text=fallback,
            reply_markup=reply_markup,
        )
    except TelegramError as exc:
        logger.error("Failed to send fallback text: %s", exc)
        return None

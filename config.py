"""Load runtime settings from environment variables / .env."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

BOT_TOKEN = (os.getenv("BOT_TOKEN") or "").strip()
CHANNEL_URL = (os.getenv("CHANNEL_URL") or "").strip()
ADMIN_ID_RAW = (os.getenv("ADMIN_ID") or "").strip()

PRODUCTS_FILE = BASE_DIR / "products.json"
DATABASE_FILE = BASE_DIR / "shop.db"
MEDIA_DIR = BASE_DIR / "media"
WELCOME_VIDEO = MEDIA_DIR / "welcome.mp4"
PROMO_IMAGE = MEDIA_DIR / "promo.jpg"

MIN_QUANTITY = 1
MAX_QUANTITY = 99
MIN_ADDRESS_LENGTH = 5


def parse_admin_id(value: str) -> int:
    if not value:
        raise ValueError("ADMIN_ID is missing")
    try:
        admin_id = int(value)
    except ValueError as exc:
        raise ValueError("ADMIN_ID must be a numeric Telegram user id") from exc
    if admin_id <= 0:
        raise ValueError("ADMIN_ID must be a positive Telegram user id")
    return admin_id


def validate_settings() -> int:
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is missing. Copy .env.example to .env and fill in the values.")
    if not CHANNEL_URL:
        raise ValueError("CHANNEL_URL is missing. Copy .env.example to .env and fill in the values.")
    if not (CHANNEL_URL.startswith("https://t.me/") or CHANNEL_URL.startswith("http://t.me/") or CHANNEL_URL.startswith("https://telegram.me/")):
        raise ValueError("CHANNEL_URL must be a Telegram link such as https://t.me/your_channel")
    return parse_admin_id(ADMIN_ID_RAW)


ADMIN_ID = parse_admin_id(ADMIN_ID_RAW) if ADMIN_ID_RAW.isdigit() else 0

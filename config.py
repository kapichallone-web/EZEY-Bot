import os
from pathlib import Path

# Lotto 8888 Telegram auto-reply bot
# Token must come from the environment or a local .env file. Never commit a real token.

BASE_DIR = Path(__file__).resolve().parent
ONEDRIVE_BOT_CODE = Path(r"C:\Users\USER\OneDrive\Bot Code")


def _load_dotenv():
    """Load KEY=VALUE pairs from .env without overriding real environment variables."""
    for env_path in (BASE_DIR / ".env", ONEDRIVE_BOT_CODE / ".env"):
        if not env_path.is_file():
            continue
        try:
            for raw in env_path.read_text(encoding="utf-8").splitlines():
                line = raw.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip().strip('"').strip("'")
                if key and key not in os.environ:
                    os.environ[key] = value
        except OSError:
            continue


_load_dotenv()


def _first_existing(*candidates):
    for candidate in candidates:
        if not candidate:
            continue
        path = Path(candidate)
        if path.is_file():
            return path
    return Path(candidates[0]) if candidates else None


MEDIA_DIR = Path(os.getenv("MEDIA_DIR", BASE_DIR / "media"))

BOT_TOKEN = (
    os.getenv("TELEGRAM_TOKEN")
    or os.getenv("BOT_TOKEN")
    or os.getenv("TELEGREAM_TOKEN")
    or ""
)

AGENT_URL = "https://t.me/Lotto8888CG"
AGENT_HANDLE = "t.me/Lotto8888CG"
REGISTER_URL = "https://t.me/Lotto888888"
REGISTER_HANDLE = "https://t.me/Lotto888888"

WELCOME_VIDEO = _first_existing(
    MEDIA_DIR / "welcome.mp4",
    ONEDRIVE_BOT_CODE / "media" / "welcome.mp4",
    ONEDRIVE_BOT_CODE / "Videos us" / "7278456099696750865.mp4",
)
ACCOUNT_VIDEO = _first_existing(
    MEDIA_DIR / "account.mp4",
    ONEDRIVE_BOT_CODE / "media" / "account.mp4",
    ONEDRIVE_BOT_CODE / "Videos us" / "08_1 (2).mp4",
)
REGISTER_PHOTO = _first_existing(
    MEDIA_DIR / "register.jpg",
    ONEDRIVE_BOT_CODE / "media" / "register.jpg",
    ONEDRIVE_BOT_CODE / "Poster us" / "photo_2026-12-23_21-52-23.jpg",
)
POSTER_5PCT = _first_existing(
    MEDIA_DIR / "poster_5pct.png",
    ONEDRIVE_BOT_CODE / "media" / "poster_5pct.png",
    ONEDRIVE_BOT_CODE / "Poster us" / "ឡូតូ8888 24ម៉ោង ប្រាក់រង្វាន់ 5%.png",
)

WELCOME_VIDEO_URL = os.getenv("WELCOME_VIDEO_URL", "")
ACCOUNT_VIDEO_URL = os.getenv("ACCOUNT_VIDEO_URL", "")
REGISTER_PHOTO_URL = os.getenv("REGISTER_PHOTO_URL", "")

BOT_DESCRIPTION = (
    "🎱 ឡូតូ8888 ជាយីហោឆ្នោតលេង ឈ្នះភ្លាមៗ! ឥតគិតថ្លៃ! ✨\n"
    "📌 មានបង្វិលប្រាក់ ជូនអតិថិជន5%(ប្រចាំខែ)🎊 💵\n"
    "✅ អ្នកអាចបង្កើត 🎱 ឡូតូ8888 ចុះ : 👇\n"
    "👉 ភ្នាក់ងារខ្ញុំ : t.me/Lotto8888CG"
)

WELCOME_TEXT = (
    "LOTTO8888 ឈ្នះឆ្នោតលេងជាប់អាស៊ីអាគ្នេយ៍ 🎁\n"
    "💵 ស្រួលលេង ទំនុកចិត្ត សុវត្ថិភាព\n"
    "🎱 បើកអាខោនឥឡូវ : t.me/Lotto8888CG"
)

ACCOUNT_TEXT = (
    "‼️ ឈ្នះឆ្នោតរៀងរាល់ម៉ោងថ្មី 💵\n"
    "🎁 ទទួលបានប្រាក់បង្វិល5% លើការភ្នាល់ LOTTO 8888 🎁\n"
    "🔥 លេងបានទាំងទឹកប្រាក់, ឈ្នះបាន ទឹកប្រាក់\n"
    "🌴 ស្រួលលេង ទំនុកចិត្ត សុវត្ថិភាព\n"
    "👇 ត្រឹមតែ 1 ម៉ឺនុយ ក៏ចាក់ភ្នាល់បាន 👇\n"
    "📲 ចុះឈ្មោះ : t.me/Lotto8888CG"
)

REGISTER_TEXT = "🎱 ចុះឈ្មោះឥតគិតថ្លៃ: https://t.me/Lotto888888"

BTN_ACCOUNT = "🎱 បើកអាខោនឥឡូវ"
BTN_REGISTER = "✅ ចុះឈ្មោះឥតគិតថ្លៃ"

BOT_COMMANDS = [
    ("start", "🎱 ចាប់ផ្តើម"),
    ("account", "🎱 បើកអាខោនឥឡូវ"),
    ("register", "✅ ចុះឈ្មោះឥតគិតថ្លៃ"),
]

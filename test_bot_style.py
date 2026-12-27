import config
from bot import get_reply_keyboard


def test_style_buttons_match_reference():
    markup = get_reply_keyboard()
    labels = [btn.text for row in markup.keyboard for btn in row]
    assert labels == [
        "🎱 បើកអាខោនឥឡូវ",
        "✅ ចុះឈ្មោះឥតគិតថ្លៃ",
    ]


def test_captions_keep_style_links():
    assert "t.me/Lotto8888CG" in config.WELCOME_TEXT
    assert "t.me/Lotto8888CG" in config.ACCOUNT_TEXT
    assert "https://t.me/Lotto888888" in config.REGISTER_TEXT
    assert "LOTTO8888" in config.WELCOME_TEXT
    assert "5%" in config.ACCOUNT_TEXT


def test_no_hardcoded_bot_token():
    for name in ("config.py", "bot.py"):
        source = open(name, encoding="utf-8").read()
        assert "AAG" not in source
        assert "8828926827" not in source
        assert "9146810864" not in source


def test_style_media_files_exist():
    assert config.WELCOME_VIDEO.is_file()
    assert config.ACCOUNT_VIDEO.is_file()
    assert config.REGISTER_PHOTO.is_file()
    assert config.POSTER_5PCT.is_file()

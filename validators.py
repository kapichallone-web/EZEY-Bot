"""Quantity, phone, and address validation."""

from __future__ import annotations

import re

from config import MAX_QUANTITY, MIN_ADDRESS_LENGTH, MIN_QUANTITY

_PHONE_CLEAN_RE = re.compile(r"[\s\-\.\(\)]+")
_KHMER_DIGITS = str.maketrans("០១២៣៤៥៦៧៨៩", "0123456789")


def normalize_digits(value: str) -> str:
    return (value or "").strip().translate(_KHMER_DIGITS)


def parse_quantity(value: str) -> int | None:
    text = normalize_digits(value)
    if not text.isdigit():
        return None
    quantity = int(text)
    if quantity < MIN_QUANTITY or quantity > MAX_QUANTITY:
        return None
    return quantity


def normalize_phone(value: str) -> str:
    text = normalize_digits(value)
    return _PHONE_CLEAN_RE.sub("", text)


def parse_phone(value: str) -> str | None:
    """Accept Cambodian mobiles: 0XXXXXXXX / 0XXXXXXXXX or +855 / 855 variants."""
    phone = normalize_phone(value)
    if phone.startswith("+"):
        phone_digits = phone[1:]
        prefix = "+"
    else:
        phone_digits = phone
        prefix = ""

    if not phone_digits.isdigit():
        return None

    if phone_digits.startswith("855"):
        national = phone_digits[3:]
        if national.startswith("0"):
            national = national[1:]
        if 8 <= len(national) <= 9:
            return f"+855{national}"
        return None

    if phone_digits.startswith("0") and 9 <= len(phone_digits) <= 10:
        return phone_digits

    if prefix == "" and 8 <= len(phone_digits) <= 9:
        return f"0{phone_digits}" if not phone_digits.startswith("0") else phone_digits

    return None


def parse_address(value: str) -> str | None:
    address = " ".join((value or "").split())
    if len(address) < MIN_ADDRESS_LENGTH:
        return None
    return address

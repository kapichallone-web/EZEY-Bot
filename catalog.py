"""Load products from products.json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from config import BASE_DIR, PRODUCTS_FILE


def load_products(path: Path | None = None) -> list[dict[str, Any]]:
    products_path = Path(path) if path else PRODUCTS_FILE
    if not products_path.is_file():
        return []

    with products_path.open(encoding="utf-8") as handle:
        raw = json.load(handle)

    if not isinstance(raw, list):
        raise ValueError("products.json must contain a list of products")

    products: list[dict[str, Any]] = []
    for index, item in enumerate(raw, start=1):
        if not isinstance(item, dict):
            continue
        name = str(item.get("name") or "").strip()
        if not name:
            continue
        try:
            price = float(item.get("price"))
        except (TypeError, ValueError):
            continue
        photo = str(item.get("photo") or "").strip()
        photo_path = Path(photo)
        if photo and not photo_path.is_absolute():
            photo_path = BASE_DIR / photo_path
        products.append(
            {
                "id": int(item.get("id") or index),
                "name": name,
                "price": price,
                "description": str(item.get("description") or "").strip(),
                "photo": str(photo_path) if photo else "",
            }
        )
    return products


def get_product(product_id: int, path: Path | None = None) -> dict[str, Any] | None:
    for product in load_products(path):
        if int(product["id"]) == int(product_id):
            return product
    return None

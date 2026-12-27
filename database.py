"""SQLite storage for orders and Telegram file_id cache."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from config import DATABASE_FILE


@contextmanager
def _connect(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    path = Path(db_path) if db_path else DATABASE_FILE
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db(db_path: Path | None = None) -> None:
    with _connect(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                username TEXT,
                full_name TEXT,
                product_id INTEGER NOT NULL,
                product_name TEXT NOT NULL,
                unit_price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                total_price REAL NOT NULL,
                phone TEXT NOT NULL,
                address TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS media_cache (
                path TEXT PRIMARY KEY,
                file_id TEXT NOT NULL,
                media_type TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )


def save_order(
    *,
    user_id: int,
    username: str | None,
    full_name: str | None,
    product_id: int,
    product_name: str,
    unit_price: float,
    quantity: int,
    phone: str,
    address: str,
    db_path: Path | None = None,
) -> int:
    total_price = round(float(unit_price) * int(quantity), 2)
    created_at = datetime.now(timezone.utc).isoformat()
    with _connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO orders (
                user_id, username, full_name, product_id, product_name,
                unit_price, quantity, total_price, phone, address, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                username,
                full_name,
                product_id,
                product_name,
                float(unit_price),
                int(quantity),
                total_price,
                phone,
                address,
                created_at,
            ),
        )
        return int(cursor.lastrowid)


def get_order(order_id: int, db_path: Path | None = None) -> dict[str, Any] | None:
    with _connect(db_path) as conn:
        row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    return dict(row) if row else None


def get_file_id(path: str, db_path: Path | None = None) -> str | None:
    with _connect(db_path) as conn:
        row = conn.execute(
            "SELECT file_id FROM media_cache WHERE path = ?",
            (path,),
        ).fetchone()
    return str(row["file_id"]) if row else None


def save_file_id(path: str, file_id: str, media_type: str, db_path: Path | None = None) -> None:
    updated_at = datetime.now(timezone.utc).isoformat()
    with _connect(db_path) as conn:
        conn.execute(
            """
            INSERT INTO media_cache (path, file_id, media_type, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(path) DO UPDATE SET
                file_id = excluded.file_id,
                media_type = excluded.media_type,
                updated_at = excluded.updated_at
            """,
            (path, file_id, media_type, updated_at),
        )


def delete_file_id(path: str, db_path: Path | None = None) -> None:
    with _connect(db_path) as conn:
        conn.execute("DELETE FROM media_cache WHERE path = ?", (path,))

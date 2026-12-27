"""Unit tests for validation, catalog, SQLite, and missing media."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import catalog
import database as db
from media import send_cached_media
from validators import parse_address, parse_phone, parse_quantity


class ValidatorTests(unittest.TestCase):
    def test_quantity_accepts_ascii_and_khmer_digits(self):
        self.assertEqual(parse_quantity("2"), 2)
        self.assertEqual(parse_quantity("១០"), 10)
        self.assertIsNone(parse_quantity("0"))
        self.assertIsNone(parse_quantity("100"))
        self.assertIsNone(parse_quantity("abc"))
        self.assertIsNone(parse_quantity("1.5"))

    def test_phone_accepts_cambodian_formats(self):
        self.assertEqual(parse_phone("012345678"), "012345678")
        self.assertEqual(parse_phone("012 345 678"), "012345678")
        self.assertEqual(parse_phone("+855 12 345 678"), "+85512345678")
        self.assertEqual(parse_phone("85512345678"), "+85512345678")
        self.assertEqual(parse_phone("០១២៣៤៥៦៧៨"), "012345678")
        self.assertIsNone(parse_phone("123"))
        self.assertIsNone(parse_phone("phone"))

    def test_address_requires_minimum_length(self):
        self.assertEqual(parse_address("  ភ្នំពេញ  "), "ភ្នំពេញ")
        self.assertIsNone(parse_address("abc"))
        self.assertIsNone(parse_address("   "))


class CatalogAndDatabaseTests(unittest.TestCase):
    def setUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tempdir.name) / "test.db"
        db.init_db(self.db_path)

    def tearDown(self):
        self.tempdir.cleanup()

    def test_load_products_json(self):
        products = catalog.load_products()
        self.assertGreaterEqual(len(products), 3)
        first = products[0]
        self.assertIn("name", first)
        self.assertIn("price", first)
        self.assertIn("description", first)
        self.assertIn("photo", first)

    def test_save_and_read_order(self):
        order_id = db.save_order(
            user_id=111,
            username="buyer",
            full_name="Buyer Name",
            product_id=1,
            product_name="អាវយឺត",
            unit_price=12.0,
            quantity=2,
            phone="012345678",
            address="ភ្នំពេញ",
            db_path=self.db_path,
        )
        saved = db.get_order(order_id, db_path=self.db_path)
        self.assertIsNotNone(saved)
        self.assertEqual(saved["quantity"], 2)
        self.assertEqual(saved["total_price"], 24.0)
        self.assertEqual(saved["phone"], "012345678")

    def test_file_id_cache_roundtrip(self):
        db.save_file_id("media/promo.jpg", "FILE123", "photo", db_path=self.db_path)
        self.assertEqual(db.get_file_id("media/promo.jpg", db_path=self.db_path), "FILE123")
        db.delete_file_id("media/promo.jpg", db_path=self.db_path)
        self.assertIsNone(db.get_file_id("media/promo.jpg", db_path=self.db_path))


class MissingMediaTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        db.init_db()

    async def test_missing_file_sends_text_fallback(self):
        bot = MagicMock()
        bot.send_message = AsyncMock(return_value=MagicMock())
        bot.send_photo = AsyncMock()
        bot.send_video = AsyncMock()

        result = await send_cached_media(
            bot=bot,
            chat_id=1,
            path="media/does-not-exist.jpg",
            media_type="photo",
            caption="caption",
            missing_text="missing",
        )

        self.assertIsNotNone(result)
        bot.send_photo.assert_not_called()
        bot.send_message.assert_awaited()
        kwargs = bot.send_message.await_args.kwargs
        self.assertEqual(kwargs["text"], "missing")

    async def test_cached_file_id_is_reused(self):
        promo = Path(__file__).resolve().parents[1] / "media" / "promo.jpg"
        cache_key = str(promo.resolve())
        db.save_file_id(cache_key, "CACHED_PROMO", "photo")

        sent = MagicMock()
        sent.photo = [MagicMock(file_id="CACHED_PROMO")]
        bot = MagicMock()
        bot.send_photo = AsyncMock(return_value=sent)
        bot.send_message = AsyncMock()

        await send_cached_media(
            bot=bot,
            chat_id=1,
            path=promo,
            media_type="photo",
            caption="promo",
        )

        bot.send_photo.assert_awaited()
        self.assertEqual(bot.send_photo.await_args.kwargs["photo"], "CACHED_PROMO")
        bot.send_message.assert_not_called()
        db.delete_file_id(cache_key)


class ProductsFileTests(unittest.TestCase):
    def test_products_json_is_valid(self):
        path = Path(__file__).resolve().parents[1] / "products.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertIsInstance(data, list)
        for item in data:
            self.assertTrue(item["name"])
            self.assertGreater(float(item["price"]), 0)


if __name__ == "__main__":
    unittest.main()

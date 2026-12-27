# Telegram Shop Bot / បូតហាងតេឡេក្រាម

Shop bot for a legal retail business in Cambodia.  
បូតហាងសម្រាប់អាជីវកម្មលក់រាយស្របច្បាប់នៅកម្ពុជា។

Default sample catalog: clothes, cosmetics, and phone accessories.  
កាតាឡុកគំរូ៖ សម្លៀកបំពាក់ គ្រឿងសម្អាង និងគ្រឿងបន្លាស់ទូរស័ព្ទ។

---

## English

### Requirements

- Windows
- Python 3.12
- PowerShell
- A Telegram bot token from [@BotFather](https://t.me/BotFather)

### Setup (PowerShell)

```powershell
cd "D:\Bot Code"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

Edit `.env`:

```
BOT_TOKEN=your_bot_token
ADMIN_ID=your_numeric_telegram_id
CHANNEL_URL=https://t.me/your_channel
```

`ADMIN_ID` is the shop owner's Telegram user id. You can get it from bots such as `@userinfobot`.

### Run

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```

### What the bot does

1. `/start` sends `media/welcome.mp4` with a Khmer caption and the reply keyboard.
2. Reply keyboard:
   - `🛍️ មើលទំនិញ` lists every product with photo, name, price, and `🛒 កុម្ម៉ង់`.
   - `✅ ចូលទៅកាន់ឆានែល` sends `media/promo.jpg` with an inline URL button to `CHANNEL_URL`.
3. Order flow: quantity → phone number → address → summary → Confirm / Cancel.
4. Confirm saves the order in SQLite (`shop.db`) and sends it to `ADMIN_ID`.
5. Quantity and Cambodian phone numbers are validated.
6. Missing media files do not crash the bot; it sends a Khmer text fallback.
7. After the first upload, Telegram `file_id` values are cached in SQLite.

### Customize

- Shop texts: `texts.py` (Khmer only). Change `SHOP_NAME` there.
- Products: `products.json` (`name`, `price`, `description`, `photo`).
- Media:
  - `media/welcome.mp4`
  - `media/promo.jpg`
  - `media/products/*.jpg`

Replace the sample files with your own photos and welcome video. Keep the same paths, or update `products.json`.

### Project files

| File | Purpose |
| --- | --- |
| `main.py` | Start the bot |
| `bot.py` | Telegram handlers and order flow |
| `texts.py` | All user-facing Khmer text |
| `products.json` | Product catalog |
| `database.py` | SQLite orders and file_id cache |
| `media.py` | Upload, cache, and missing-file fallback |
| `validators.py` | Quantity, phone, and address checks |
| `.env.example` | Environment template |

---

## ភាសាខ្មែរ

### តម្រូវការ

- Windows
- Python 3.12
- PowerShell
- Token បូតពី [@BotFather](https://t.me/BotFather)

### ការដំឡើង (PowerShell)

```powershell
cd "D:\Bot Code"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
```

កែឯកសារ `.env`៖

```
BOT_TOKEN=your_bot_token
ADMIN_ID=your_numeric_telegram_id
CHANNEL_URL=https://t.me/your_channel
```

`ADMIN_ID` គឺជាលេខ Telegram របស់ម្ចាស់ហាង។ អាចយកលេខនេះពីបូតដូចជា `@userinfobot`។

### របៀបដំណើរការ

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```

### មុខងារបូត

1. `/start` ផ្ញើ `media/welcome.mp4` ជាមួយអត្ថបទស្វាគមន៍ជាភាសាខ្មែរ និងប៊ូតុងម៉ឺនុយ។
2. ប៊ូតុងម៉ឺនុយ៖
   - `🛍️ មើលទំនិញ` បង្ហាញទំនិញនីមួយៗ ជាមួយរូបភាព ឈ្មោះ តម្លៃ និងប៊ូតុង `🛒 កុម្ម៉ង់`។
   - `✅ ចូលទៅកាន់ឆានែល` ផ្ញើ `media/promo.jpg` និងប៊ូតុងភ្ជាប់ទៅ `CHANNEL_URL`។
3. ការកុម្ម៉ង់៖ ចំនួន → លេខទូរស័ព្ទ → អាសយដ្ឋាន → សេចក្តីសង្ខេប → បញ្ជាក់ / បោះបង់។
4. ពេលចុចបញ្ជាក់ បូតរក្សាទុកការកុម្ម៉ង់ក្នុង SQLite (`shop.db`) ហើយផ្ញើទៅ `ADMIN_ID`។
5. បូតពិនិត្យចំនួន និងលេខទូរស័ព្ទកម្ពុជា។
6. បើឯកសារមេឌៀបាត់ បូតមិនគាំងទេ ហើយផ្ញើសារជាអក្សរជំនួស។
7. បន្ទាប់ពីផ្ទុកឡើងលើកដំបូង បូតរក្សាទុក `file_id` របស់ Telegram ក្នុង SQLite។

### ការកែតម្រូវ

- អត្ថបទហាង៖ `texts.py` (ភាសាខ្មែរ)។ ប្តូរ `SHOP_NAME` នៅទីនេះ។
- ទំនិញ៖ `products.json` (`name`, `price`, `description`, `photo`)។
- មេឌៀ៖
  - `media/welcome.mp4`
  - `media/promo.jpg`
  - `media/products/*.jpg`

សូមជំនួសឯកសារគំរូដោយរូបភាព និងវីដេអូពិតរបស់ហាង។ រក្សាផ្លូវឯកសារដដែល ឬកែ `products.json`។

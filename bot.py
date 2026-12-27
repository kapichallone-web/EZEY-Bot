"""Telegram shop bot handlers."""

from __future__ import annotations

import logging

from telegram import (
    BotCommand,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
    Update,
)
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

import catalog
import config
import database as db
import texts
from media import send_cached_media
from validators import parse_address, parse_phone, parse_quantity

logger = logging.getLogger(__name__)

ASK_QTY, ASK_PHONE, ASK_ADDRESS, CONFIRM_ORDER = range(4)


def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        [
            [KeyboardButton(texts.BTN_PRODUCTS)],
            [KeyboardButton(texts.BTN_CHANNEL)],
        ],
        resize_keyboard=True,
    )


def channel_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(texts.BTN_OPEN_CHANNEL, url=config.CHANNEL_URL)]]
    )


def order_keyboard(product_id: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton(texts.BTN_ORDER, callback_data=f"order:{product_id}")]]
    )


def confirm_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(texts.BTN_CONFIRM, callback_data="confirm:yes"),
                InlineKeyboardButton(texts.BTN_CANCEL, callback_data="confirm:no"),
            ]
        ]
    )


def _is_menu_text(text: str) -> bool:
    value = (text or "").strip()
    return value in {
        texts.BTN_PRODUCTS,
        texts.BTN_CHANNEL,
        "មើលទំនិញ",
        "ចូលទៅកាន់ Channel",
        "ចូលទៅកាន់ឆានែល",
        "✅ចូលទៅកាន់ឆានែល",
    }


async def post_init(application: Application) -> None:
    try:
        await application.bot.set_my_commands(
            [
                BotCommand("start", texts.CMD_START),
                BotCommand("products", texts.CMD_PRODUCTS),
                BotCommand("cancel", texts.CMD_CANCEL),
            ]
        )
    except Exception as exc:
        logger.error("Failed to set bot commands: %s", exc)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not update.message:
        return ConversationHandler.END
    context.user_data.pop("order", None)
    await send_cached_media(
        bot=context.bot,
        chat_id=update.effective_chat.id,
        path=config.WELCOME_VIDEO,
        media_type="video",
        caption=texts.WELCOME_CAPTION,
        missing_text=f"{texts.WELCOME_MEDIA_MISSING}\n\n{texts.WELCOME_CAPTION}",
    )
    await update.message.reply_text(texts.MENU_HINT, reply_markup=main_keyboard())
    return ConversationHandler.END


async def show_products(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.message
    if not message:
        return
    products = catalog.load_products()
    if not products:
        await message.reply_text(texts.PRODUCTS_EMPTY, reply_markup=main_keyboard())
        return

    await message.reply_text(texts.PRODUCTS_HEADER, reply_markup=main_keyboard())
    for product in products:
        caption = texts.PRODUCT_CARD.format(
            name=product["name"],
            price=product["price"],
            description=product["description"] or "-",
        )
        await send_cached_media(
            bot=context.bot,
            chat_id=update.effective_chat.id,
            path=product["photo"],
            media_type="photo",
            caption=caption,
            reply_markup=order_keyboard(product["id"]),
            missing_text=f"{texts.PRODUCT_PHOTO_MISSING}\n\n{caption}",
        )


async def show_channel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message:
        return
    await send_cached_media(
        bot=context.bot,
        chat_id=update.effective_chat.id,
        path=config.PROMO_IMAGE,
        media_type="photo",
        caption=texts.CHANNEL_CAPTION,
        reply_markup=channel_keyboard(),
        missing_text=texts.CHANNEL_MEDIA_MISSING,
    )


async def begin_order(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    if not query or not query.data:
        return ConversationHandler.END
    await query.answer()
    try:
        product_id = int(query.data.split(":", 1)[1])
    except (IndexError, ValueError):
        await query.message.reply_text(texts.UNKNOWN_PRODUCT)
        return ConversationHandler.END

    product = catalog.get_product(product_id)
    if not product:
        await query.message.reply_text(texts.UNKNOWN_PRODUCT)
        return ConversationHandler.END

    context.user_data["order"] = {
        "product_id": product["id"],
        "name": product["name"],
        "price": float(product["price"]),
    }
    await query.message.reply_text(texts.ASK_QUANTITY)
    return ASK_QTY


async def receive_quantity(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not update.message or not update.message.text:
        return ASK_QTY
    if _is_menu_text(update.message.text):
        await update.message.reply_text(texts.ORDER_IN_PROGRESS)
        return ASK_QTY
    quantity = parse_quantity(update.message.text)
    if quantity is None:
        await update.message.reply_text(texts.INVALID_QUANTITY)
        return ASK_QTY
    order = context.user_data.get("order")
    if not order:
        await update.message.reply_text(texts.ORDER_SESSION_EXPIRED)
        return ConversationHandler.END
    order["quantity"] = quantity
    await update.message.reply_text(texts.ASK_PHONE)
    return ASK_PHONE


async def receive_phone(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not update.message or not update.message.text:
        return ASK_PHONE
    if _is_menu_text(update.message.text):
        await update.message.reply_text(texts.ORDER_IN_PROGRESS)
        return ASK_PHONE
    phone = parse_phone(update.message.text)
    if phone is None:
        await update.message.reply_text(texts.INVALID_PHONE)
        return ASK_PHONE
    order = context.user_data.get("order")
    if not order:
        await update.message.reply_text(texts.ORDER_SESSION_EXPIRED)
        return ConversationHandler.END
    order["phone"] = phone
    await update.message.reply_text(texts.ASK_ADDRESS)
    return ASK_ADDRESS


async def receive_address(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    if not update.message or not update.message.text:
        return ASK_ADDRESS
    if _is_menu_text(update.message.text):
        await update.message.reply_text(texts.ORDER_IN_PROGRESS)
        return ASK_ADDRESS
    address = parse_address(update.message.text)
    if address is None:
        await update.message.reply_text(texts.INVALID_ADDRESS)
        return ASK_ADDRESS
    order = context.user_data.get("order")
    if not order:
        await update.message.reply_text(texts.ORDER_SESSION_EXPIRED)
        return ConversationHandler.END
    order["address"] = address
    total = round(float(order["price"]) * int(order["quantity"]), 2)
    await update.message.reply_text(
        texts.ORDER_SUMMARY.format(
            name=order["name"],
            quantity=order["quantity"],
            price=order["price"],
            total=total,
            phone=order["phone"],
            address=order["address"],
        ),
        reply_markup=confirm_keyboard(),
    )
    return CONFIRM_ORDER


async def confirm_order(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    if not query:
        return CONFIRM_ORDER
    await query.answer()
    order = context.user_data.get("order")
    if not order or "address" not in order:
        await query.message.reply_text(texts.ORDER_SESSION_EXPIRED)
        return ConversationHandler.END

    if query.data == "confirm:no":
        context.user_data.pop("order", None)
        await query.message.reply_text(texts.ORDER_CANCELLED, reply_markup=main_keyboard())
        return ConversationHandler.END

    user = update.effective_user
    try:
        order_id = db.save_order(
            user_id=user.id if user else 0,
            username=user.username if user else None,
            full_name=user.full_name if user else None,
            product_id=int(order["product_id"]),
            product_name=order["name"],
            unit_price=float(order["price"]),
            quantity=int(order["quantity"]),
            phone=order["phone"],
            address=order["address"],
        )
    except Exception as exc:
        logger.exception("Failed to save order: %s", exc)
        await query.message.reply_text(texts.ORDER_SAVE_FAILED)
        return CONFIRM_ORDER

    total = round(float(order["price"]) * int(order["quantity"]), 2)
    customer = (user.full_name if user else "") or (user.username if user else "") or "-"
    admin_text = texts.ADMIN_NEW_ORDER.format(
        order_id=order_id,
        customer=customer,
        user_id=user.id if user else "-",
        name=order["name"],
        quantity=order["quantity"],
        price=order["price"],
        total=total,
        phone=order["phone"],
        address=order["address"],
    )
    try:
        await context.bot.send_message(chat_id=config.ADMIN_ID, text=admin_text)
    except Exception as exc:
        logger.error("Failed to notify admin %s: %s", config.ADMIN_ID, exc)

    context.user_data.pop("order", None)
    await query.message.reply_text(
        texts.ORDER_CONFIRMED.format(order_id=order_id),
        reply_markup=main_keyboard(),
    )
    return ConversationHandler.END


async def order_busy(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text(texts.ORDER_IN_PROGRESS)
    return None


async def cancel_order(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.pop("order", None)
    if update.callback_query:
        await update.callback_query.answer()
        await update.callback_query.message.reply_text(
            texts.ORDER_CANCELLED, reply_markup=main_keyboard()
        )
    elif update.message:
        await update.message.reply_text(texts.HELP_CANCEL, reply_markup=main_keyboard())
    return ConversationHandler.END


async def menu_dispatcher(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return
    text = update.message.text.strip()
    if text in {texts.BTN_PRODUCTS, "មើលទំនិញ"}:
        await show_products(update, context)
        return
    if text in {
        texts.BTN_CHANNEL,
        "ចូលទៅកាន់ Channel",
        "ចូលទៅកាន់ឆានែល",
        "✅ចូលទៅកាន់ឆានែល",
    }:
        await show_channel(update, context)
        return
    await update.message.reply_text(texts.UNKNOWN_MESSAGE, reply_markup=main_keyboard())


def build_application() -> Application:
    application = (
        ApplicationBuilder()
        .token(config.BOT_TOKEN)
        .post_init(post_init)
        .concurrent_updates(False)
        .build()
    )

    order_conversation = ConversationHandler(
        entry_points=[CallbackQueryHandler(begin_order, pattern=r"^order:\d+$")],
        states={
            ASK_QTY: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_quantity)],
            ASK_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_phone)],
            ASK_ADDRESS: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_address)],
            CONFIRM_ORDER: [
                CallbackQueryHandler(confirm_order, pattern=r"^confirm:(yes|no)$")
            ],
        },
        fallbacks=[
            CommandHandler("cancel", cancel_order),
            CommandHandler("start", start_command),
            CommandHandler("products", order_busy),
            CallbackQueryHandler(cancel_order, pattern=r"^confirm:no$"),
        ],
        allow_reentry=True,
    )

    # Conversation handler must be registered first so /start and /cancel
    # can end an active order instead of leaving the state stuck.
    application.add_handler(order_conversation)
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("products", show_products))
    application.add_handler(CommandHandler("cancel", cancel_order))
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, menu_dispatcher)
    )
    return application


def main() -> None:
    logging.basicConfig(
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        level=logging.INFO,
    )
    try:
        config.ADMIN_ID = config.validate_settings()
        db.init_db()
        catalog.load_products()
    except ValueError as exc:
        print(f"Configuration error: {exc}")
        raise SystemExit(1) from exc

    print("==================================================")
    print(f" Starting shop bot: {texts.SHOP_NAME}")
    print(" Run: python main.py")
    print("==================================================")

    application = build_application()
    print("Bot is active and listening for messages...")
    application.run_polling(drop_pending_updates=True)

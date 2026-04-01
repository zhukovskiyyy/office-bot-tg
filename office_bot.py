"""
Офисный Telegram бот для сбора предложений, жалоб, вопросов и благодарностей.
Токен и ID администраторов берутся из переменных окружения.
"""

import os
import logging
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
    ConversationHandler,
)

# ============================================================
#  НАСТРОЙКИ — задаются через переменные окружения на Render
# ============================================================

BOT_TOKEN = os.environ["BOT_TOKEN"]

# ADMIN_IDS задаётся как строка через запятую: "123456789,987654321"
ADMIN_IDS = [int(x.strip()) for x in os.environ["ADMIN_IDS"].split(",")]

# ============================================================

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# Состояния диалога
CHOOSING, TYPING = range(2)

# Категории
CATEGORIES = {
    "proposal":  ("💡 Предложение",   "Напишите ваше предложение:"),
    "complaint": ("😤 Жалоба",        "Опишите вашу жалобу:"),
    "question":  ("❓ Вопрос",        "Напишите ваш вопрос:"),
    "gratitude": ("🙏 Благодарность", "Кому и за что хотите сказать спасибо?"),
    "idea":      ("🚀 Идея",          "Опишите вашу идею:"),
    "problem":   ("🔧 Проблема",      "Опишите проблему:"),
    "other":     ("📝 Другое",        "Напишите ваше сообщение:"),
}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    keyboard = [
        [InlineKeyboardButton(label, callback_data=key)]
        for key, (label, _) in CATEGORIES.items()
    ]
    await update.message.reply_text(
        "👋 Привет! Это анонимный бот обратной связи.\n\n"
        "🔒 Ваше сообщение будет отправлено руководству *анонимно* — "
        "никто не узнает, кто его написал.\n\n"
        "Выберите тип сообщения:",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )
    return CHOOSING


async def category_chosen(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()

    category = query.data
    if category not in CATEGORIES:
        return CHOOSING

    context.user_data["category"] = category
    _, prompt = CATEGORIES[category]

    await query.edit_message_text(
        f"{prompt}\n\n_(Отправьте следующим сообщением)_",
        parse_mode="Markdown",
    )
    return TYPING


async def receive_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user = update.effective_user
    text = update.message.text
    category_key = context.user_data.get("category", "unknown")
    category_label, _ = CATEGORIES.get(category_key, ("Неизвестно", ""))

    admin_text = (
        f"📬 *Новое сообщение — {category_label}*\n\n"
        f"👤 *От:* {user.full_name}\n"
        f"🔗 *Username:* @{user.username if user.username else '—'}\n"
        f"🆔 *User ID:* `{user.id}`\n\n"
        f"💬 *Текст:*\n{text}"
    )

    sent = 0
    for admin_id in ADMIN_IDS:
        try:
            await context.bot.send_message(
                chat_id=admin_id,
                text=admin_text,
                parse_mode="Markdown",
            )
            sent += 1
        except Exception as e:
            logger.error(f"Не удалось отправить сообщение админу {admin_id}: {e}")

    if sent > 0:
        await update.message.reply_text(
            "✅ *Спасибо!* Ваше сообщение анонимно отправлено руководству.\n\n"
            "Чтобы отправить ещё одно — нажмите /start",
            parse_mode="Markdown",
        )
    else:
        await update.message.reply_text(
            "⚠️ Возникла техническая проблема. Попробуйте позже или обратитесь лично.\n\n"
            "Нажмите /start чтобы начать заново.",
        )

    context.user_data.clear()
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    context.user_data.clear()
    await update.message.reply_text("❌ Отменено. Нажмите /start чтобы начать заново.")
    return ConversationHandler.END


async def unknown_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text("Нажмите /start чтобы начать.")


def main() -> None:
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSING: [CallbackQueryHandler(category_chosen)],
            TYPING:   [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_message)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_message=False,
    )

    app.add_handler(conv_handler)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, unknown_message))

    async def run():
        async with app:
            await app.start()
            await app.updater.start_polling(allowed_updates=Update.ALL_TYPES)
            logger.info("Бот запущен. Ctrl+C для остановки.")
            await asyncio.Event().wait()

    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        logger.info("Бот остановлен.")


if __name__ == "__main__":
    main()

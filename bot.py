""" Простой Telegram-бот для приёма пожеланий из Mini App. """

import json
import logging
import os

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    WebAppInfo,
    ReplyKeyboardRemove,
)
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
)

# ============ НАСТРОЙКИ (берутся из переменных окружения) ============
TOKEN = os.getenv("BOT_TOKEN")
OWNER_CHAT_ID_STR = os.getenv("OWNER_CHAT_ID", "0")
MINI_APP_URL = os.getenv(
    "MINI_APP_URL", "https://hasenevicvlad-cpu.github.io/svoyekaroch/?v=3"
)

# ====================================================================

print("=== Запуск бота ===")
print(f"BOT_TOKEN найден: {'Да' if TOKEN else 'НЕТ!'}")
print(f"OWNER_CHAT_ID: {OWNER_CHAT_ID_STR}")
print(f"MINI_APP_URL: {MINI_APP_URL}")

if not TOKEN:
    raise ValueError("Не указан BOT_TOKEN в переменных окружения!")

try:
    OWNER_CHAT_ID = int(OWNER_CHAT_ID_STR)
except ValueError:
    raise ValueError(f"OWNER_CHAT_ID должен быть числом, сейчас: {OWNER_CHAT_ID_STR}")

if OWNER_CHAT_ID == 0:
    raise ValueError("Не указан OWNER_CHAT_ID в переменных окружения!")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start — открывает мини-приложение через inline-кнопку."""
    # ❗️ Важно: для работы sendData() нужна именно InlineKeyboardButton с web_app
    keyboard = [
        [
            InlineKeyboardButton(
                text="✍️ Написать пожелания",
                web_app=WebAppInfo(url=MINI_APP_URL),
            )
        ]
    ]
    await update.message.reply_text(
        "Привет! \n\n"
        "Нажми кнопку ниже и расскажи, что тебе хочется в подарок.\n"
        "Можно выбрать категории и написать всё, что угодно.",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def web_app_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получаем данные из Mini App и пересылаем владельцу."""
    # Логируем сырой апдейт для отладки (видно в Railway → Logs)
    logger.info("RAW UPDATE: %s", update.to_dict())

    data_str = update.effective_message.web_app_data.data
    user = update.effective_user

    try:
        data = json.loads(data_str)
    except json.JSONDecodeError:
        data = {"raw": data_str}

    name = data.get("name") or user.first_name or "Неизвестно"
    categories = data.get("categories") or []
    wishes = data.get("wishes") or "—"
    date = data.get("date") or ""
    cats_text = ", ".join(categories) if categories else "не указаны"

    message = (
        f"*Новые пожелания!*\n\n"
        f"От: *{name}* (@{user.username or 'без username'})\n"
        f"ID: `{user.id}`\n"
        f"{date}\n\n"
        f"*Категории:*\n{cats_text}\n\n"
        f"✍️ *Пожелания:*\n{wishes}"
    )

    # Отправляем владельцу
    await context.bot.send_message(
        chat_id=OWNER_CHAT_ID, text=message, parse_mode="Markdown"
    )

    # Подтверждение пользователю + убираем клавиатуру
    await update.message.reply_text(
        "Спасибо! Твои пожелания отправлены.\nСкоро что-нибудь появится 😊",
        reply_markup=ReplyKeyboardRemove(),
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Просто нажми /start и заполни форму с пожеланиями."
    )


def main():
    app = Application.builder().token(TOKEN).build()

    # Отладочный хендлер (group=-1), чтобы видеть ВСЕ апдейты в логах.
    async def debug_all(update: Update, context: ContextTypes.DEFAULT_TYPE):
        logger.info("DEBUG RAW UPDATE: %s", update.to_dict())

    app.add_handler(MessageHandler(filters.ALL, debug_all), group=-1)

    # Основные хендлеры
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(
        MessageHandler(filters.StatusUpdate.WEB_APP_DATA, web_app_data)
    )

    logger.info("Бот запущен...")
    # drop_pending_updates=True помогает избежать конфликтов при перезапуске
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)


if __name__ == "__main__":
    main()
if __name__ == "__main__":
    main()

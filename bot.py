"""
Простой Telegram-бот для приёма пожеланий из Mini App.

Как использовать:
1. Создай бота у @BotFather → получи TOKEN
2. Узнай свой chat_id (можно через @userinfobot)
3. Вставь TOKEN и OWNER_CHAT_ID ниже
4. Запусти: python bot.py
5. Задеплой index.html на любой HTTPS-хостинг (GitHub Pages, Vercel, Netlify...)
6. В @BotFather: /newapp → привяжи URL к боту
"""

import json
import logging
import os
from telegram import Update, KeyboardButton, ReplyKeyboardMarkup, WebAppInfo, ReplyKeyboardRemove
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

# ============ НАСТРОЙКИ (берутся из переменных окружения) ============
TOKEN = os.getenv("BOT_TOKEN")
OWNER_CHAT_ID_STR = os.getenv("OWNER_CHAT_ID", "0")
MINI_APP_URL = os.getenv("MINI_APP_URL", "https://hasenevicvlad-cpu.github.io/svoyekaroch/")
# ====================================================================

print("=== Запуск бота ===")
print(f"BOT_TOKEN найден: {'Да' if TOKEN else 'НЕТ!'}")
print(f"OWNER_CHAT_ID: {OWNER_CHAT_ID_STR}")
print(f"MINI_APP_URL: {MINI_APP_URL}")

if not TOKEN:
    raise ValueError("Не указан BOT_TOKEN в переменных окружения! Добавь его в Railway → Variables")

try:
    OWNER_CHAT_ID = int(OWNER_CHAT_ID_STR)
except ValueError:
    raise ValueError(f"OWNER_CHAT_ID должен быть числом, сейчас: {OWNER_CHAT_ID_STR}")

if OWNER_CHAT_ID == 0:
    raise ValueError("Не указан OWNER_CHAT_ID в переменных окружения!")


logging.basicConfig(format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO)
logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start — открывает мини-приложение"""
    keyboard = [
        [KeyboardButton(
            text="✍️ Написать пожелания",
            web_app=WebAppInfo(url=MINI_APP_URL)
        )]
    ]
    await update.message.reply_text(
        "Привет! 💝\n\n"
        "Нажми кнопку ниже и расскажи, что тебе хочется в подарок.\n"
        "Можно выбрать категории и написать всё, что угодно.",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )


async def web_app_data(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получаем данные из Mini App и пересылаем владельцу"""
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
        f"🎁 *Новые пожелания!*\n\n"
        f"👤 От: *{name}* (@{user.username or 'без username'})\n"
        f"🆔 ID: `{user.id}`\n"
        f"📅 {date}\n\n"
        f"📂 *Категории:*\n{cats_text}\n\n"
        f"✍️ *Пожелания:*\n{wishes}"
    )

    # Отправляем тебе
    await context.bot.send_message(
        chat_id=OWNER_CHAT_ID,
        text=message,
        parse_mode="Markdown"
    )

    # Подтверждение девушке + убираем клавиатуру
    await update.message.reply_text(
        "Спасибо! 💕 Твои пожелания отправлены.\n"
        "Скоро что-нибудь появится 😉",
        reply_markup=ReplyKeyboardRemove()
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Просто нажми /start и заполни форму с пожеланиями."
    )


def main():
    app = Application.builder().token(TOKEN).build()
import logging
logger = logging.getLogger(__name__)

async def debug_all(update, context):
    logger.info("RAW UPDATE: %s", update.to_dict())

# group=-1 гарантирует, что этот хендлер сработает РАНЬШЕ всех остальных
application.add_handler(
    MessageHandler(filters.ALL, debug_all), group=-1
)
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, web_app_data))

    logger.info("Бот запущен...")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()

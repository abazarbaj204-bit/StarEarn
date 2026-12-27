
import telebot
import sqlite3
import os
from telebot.types import ReplyKeyboardMarkup, KeyboardButton

import os

BOT_TOKEN = os.getenv("9202478088:AAHD2QYpbgmoptw7Pcu8BXluWp9Vu20YwC8")

bot = telebot.TeleBot(BOT_TOKEN)

db = sqlite3.connect("starearn.db", check_same_thread=False)
cursor = db.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    balance INTEGER DEFAULT 0,
    referrals INTEGER DEFAULT 0
)
""")
db.commit()


def menu():
    markup = ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("⭐ Заработать", "👤 Профиль")
    markup.row("👥 Рефералы", "💸 Вывод")
    return markup


@bot.message_handler(commands=["start"])
def start(message):
    user_id = message.from_user.id

    cursor.execute("SELECT user_id FROM users WHERE user_id=?", (user_id,))
    exists = cursor.fetchone()

    if not exists:
        cursor.execute(
            "INSERT INTO users (user_id) VALUES (?)", (user_id,)
        )

        args = message.text.split()

        if len(args) > 1 and args[1].isdigit():
            referrer = int(args[1])

            if referrer != user_id:
                cursor.execute(
                    "SELECT user_id FROM users WHERE user_id=?",
                    (referrer,)
                )
                if cursor.fetchone():
                    cursor.execute(
                        "UPDATE users SET balance=balance+30, "
                        "referrals=referrals+1 WHERE user_id=?",
                        (referrer,)
                    )

        db.commit()

    bot.send_message(
        message.chat.id,
        "⭐ Добро пожаловать в StarEarn!\n\n"
        "Зарабатывай Telegram Stars за приглашения "
        "и выполнение заданий!",
        reply_markup=menu()
    )


@bot.message_handler(func=lambda m: m.text == "👤 Профиль")
def profile(message):
    user_id = message.from_user.id

    cursor.execute(
        "SELECT balance, referrals FROM users WHERE user_id=?",
        (user_id,)
    )
    data = cursor.fetchone()

    if data:
        balance = data[0] / 10
        referrals = data[1]

        bot.send_message(
            message.chat.id,
            f"👤 Твой профиль\n\n"
            f"⭐ Баланс: {balance:.1f} Stars\n"
            f"👥 Рефералов: {referrals}"
        )


@bot.message_handler(func=lambda m: m.text == "👥 Рефералы")
def referrals(message):
    user_id = message.from_user.id
    username = bot.get_me().username

    link = f"https://t.me/{username}?start={user_id}"

    bot.send_message(
        message.chat.id,
        f"👥 Твоя реферальная ссылка:\n\n"
        f"{link}\n\n"
        f"⭐ За каждого приглашённого: 3 Stars"
    )


@bot.message_handler(func=lambda m: m.text == "⭐ Заработать")
def earn(message):
    bot.send_message(
        message.chat.id,
        "⭐ Задания на подписку скоро появятся!"
    )


@bot.message_handler(func=lambda m: m.text == "💸 Вывод")
def withdraw(message):
    bot.send_message(
        message.chat.id,
        "💸 Вывод Stars будет доступен после настройки заявок."
    )


print("StarEarn запущен!")
bot.infinity_polling(skip_pending=True)

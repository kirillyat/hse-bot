import os
import dotenv
import telebot
import sqlite3

dotenv.load_dotenv()

token = os.environ.get("TELEBOT_TOKEN")

bot = telebot.TeleBot(token)

# Создаем таблицу при запуске
conn = sqlite3.connect("data.db")
c = conn.cursor()
c.execute(
    "CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, message_count INTEGER)"
)
conn.commit()
conn.close()


def inc_message_count(user_id):
    # Создаем новое соединение в каждой функции
    conn = sqlite3.connect("data.db")
    c = conn.cursor()

    c.execute(
        "INSERT INTO users (user_id, message_count) VALUES (?, 1) ON CONFLICT (user_id) DO UPDATE SET message_count = message_count + 1",
        (user_id,),
    )
    conn.commit()
    conn.close()


def get_message_count(user_id):
    # Создаем новое соединение в каждой функции
    conn = sqlite3.connect("data.db")
    c = conn.cursor()

    c.execute("SELECT message_count FROM users WHERE user_id = ?", (user_id,))
    result = c.fetchone()[0]

    conn.close()
    return result


@bot.message_handler(commands=["start"])
def start_message(message: telebot.types.Message):
    inc_message_count(message.from_user.id)
    if message.from_user.is_premium:
        bot.send_message(message.chat.id, "Добро пожаловать, я бот-помощник")
    else:
        bot.send_message(message.chat.id, "Привет, я бот-помощник")


@bot.message_handler(commands=["my_counter"])
def my_counter_message(message: telebot.types.Message):
    inc_message_count(message.from_user.id)
    bot.send_message(
        message.chat.id,
        f"Вы отправили {get_message_count(message.from_user.id)} сообщений",
    )


@bot.message_handler(commands=["menu"])
def help_message(message: telebot.types.Message):
    inc_message_count(message.from_user.id)
    keyboard = telebot.types.ReplyKeyboardMarkup()
    button = telebot.types.KeyboardButton("Помощь")
    button2 = telebot.types.KeyboardButton("Помощь2")
    keyboard.add(button, button2)
    bot.send_message(message.chat.id, "нажмите на кнопку", reply_markup=keyboard)


@bot.message_handler(commands=["menu2"])
def help2_message(message: telebot.types.Message):
    inc_message_count(message.from_user.id)

    keyboard = telebot.types.InlineKeyboardMarkup(row_width=1)
    button = telebot.types.InlineKeyboardButton(
        text="Помощь", callback_data="help_menu2_callback"
    )
    button2 = telebot.types.InlineKeyboardButton(
        text="отмена", callback_data="cancel_menu2_callback"
    )
    button3 = telebot.types.InlineKeyboardButton(
        text="leetcode", url=f"https://leetcode.com/u/{message.from_user.username}"
    )
    keyboard.add(button, button2, button3)
    bot.send_message(message.chat.id, "нажмите на кнопку", reply_markup=keyboard)


@bot.callback_query_handler(func=lambda call: call.data == "help_menu2_callback")
def help_menu2_callback(call: telebot.types.CallbackQuery):
    bot.send_message(call.message.chat.id, "Помощь2 предоставлена")


@bot.callback_query_handler(func=lambda call: call.data == "cancel_menu2_callback")
def help_menu2_callback(call: telebot.types.CallbackQuery):
    bot.send_message(call.message.chat.id, "Помощь не предоставлена")


bot.polling()

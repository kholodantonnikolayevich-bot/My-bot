import telebot
import json
import os
from datetime import date
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

# ТВОЙ ТОКЕН ОТ BOTFATHER
TOKEN = "8999055476:AAF3lmSWYkN0ALXq953UjhJdWMD5HbPDm0o"

bot = telebot.TeleBot(TOKEN)
DATA_FILE = "users.json"

def load():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return {}

def save(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

keyboard = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
keyboard.row("🚭 Не курю +1", "📊 Прогресс")
keyboard.row("🏆 Зал славы")

@bot.message_handler(commands=['start'])
def start(msg):
    uid = str(msg.from_user.id)
    data = load()
    if uid not in data:
        data[uid] = {"nostreak": 0, "last": None, "achievements": []}
        save(data)
    bot.send_message(msg.chat.id, "⚔️ Добро пожаловать! Жми 'Не курю +1'.", reply_markup=keyboard)

@bot.message_handler(func=lambda m: True)
def handle(msg):
    uid = str(msg.from_user.id)
    data = load()
    if uid not in data:
        bot.send_message(msg.chat.id, "Нажми /start")
        return

    user = data[uid]
    today = str(date.today())

    if msg.text == "🚭 Не курю +1":
        if user["last"] == today:
            bot.send_message(msg.chat.id, "⏳ Уже отмечался сегодня!")
            return

        user["nostreak"] += 1
        user["last"] = today

        new_ach = []
        s = user["nostreak"]
        if s == 1:
            new_ach.append("🌱 Первый шаг")
        elif s == 3:
            new_ach.append("🥉 Бронзовые лёгкие")
        elif s == 7:
            new_ach.append("🥈 Серебряная воля")
        elif s == 30:
            new_ach.append("🥇 Легенда")

        for ach in new_ach:
            if ach not in user["achievements"]:
                user["achievements"].append(ach)
                bot.send_message(msg.chat.id, f"🎉 АЧИВКА!\n{ach}")

        save(data)
        bot.send_message(msg.chat.id, f"✅ Засчитано! Стрик: {s} дн.")

    elif msg.text == "📊 Прогресс":
        bot.send_message(msg.chat.id, f"🚭 Не куришь: {user['nostreak']} дн.")

    elif msg.text == "🏆 Зал славы":
        ach = user.get("achievements", [])
        if ach:
            bot.send_message(msg.chat.id, "🏆 Трофеи:\n" + "\n".join(ach))
        else:
            bot.send_message(msg.chat.id, "🏆 Пусто. Начни путь!")

# Фейковый веб-сервер для Render
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is running!")

def run_server():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), Handler)
    server.serve_forever()

# Запускаем сервер в отдельном потоке
threading.Thread(target=run_server, daemon=True).start()

# Запускаем бота
bot.polling(none_stop=True)

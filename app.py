import telebot, requests, threading, time, random, string, os
from flask import Flask

# Твой токен
TOKEN = '8495035688:AAECELz9uzrSU9v9lnmycIBBPSS7ACRDprk'
bot = telebot.TeleBot(TOKEN)
DOMAIN = "1secmail.com"

# Заглушка для Рендера, чтобы он видел порт
app = Flask(__name__)
@app.route('/')
def index(): return "Бот живой!"

@bot.message_handler(commands=['start'])
def start(m):
    kb = telebot.types.InlineKeyboardMarkup()
    kb.add(telebot.types.InlineKeyboardButton("📧 Создать почту", callback_data="gen"))
    bot.send_message(m.chat.id, "Бот на Render ожил! Жми кнопку:", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data == "gen")
def gen(c):
    try: bot.answer_callback_query(c.id)
    except: pass
    name = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    mail = f"{name}@{DOMAIN}"
    bot.send_message(c.message.chat.id, f"Твоя почта: `{mail}`", parse_mode="Markdown")

    def check():
        for _ in range(40):
            time.sleep(15)
            try:
                r = requests.get(f"https://www.1secmail.com/api/v1/?action=getMessages&login={name}&domain={DOMAIN}").json()
                if r:
                    for msg in r:
                        f = requests.get(f"https://www.1secmail.com/api/v1/?action=readMessage&login={name}&domain={DOMAIN}&id={msg['id']}").json()
                        bot.send_message(c.message.chat.id, f"📩 ПИСЬМО!\n\n{f['textBody']}")
            except: pass
    threading.Thread(target=check, daemon=True).start()

def run_bot():
    bot.infinity_polling()

if __name__ == "__main__":
    # Запуск бота в отдельном потоке
    threading.Thread(target=run_bot).start()
    # Запуск сервера на порту, который требует Render
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)

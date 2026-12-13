import telebot, requests, threading, time, random, string, os
from http.server import HTTPServer, BaseHTTPRequestHandler

TOKEN = '8495035688:AAGO9jlb1pGy3_zXrymFzmfCD0iysyxktoI' 
bot = telebot.TeleBot(TOKEN)
DOMAIN = "1secmail.com"

# Костыль для Рендера - имитируем работу сайта
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive")

def run_health_check():
    port = int(os.environ.get("PORT", 10000))
    httpd = HTTPServer(('0.0.0.0', port), HealthCheckHandler)
    httpd.serve_forever()

@bot.message_handler(commands=['start'])
def start(m):
    kb = telebot.types.InlineKeyboardMarkup()
    kb.add(telebot.types.InlineKeyboardButton("📧 Создать почту", callback_data="gen"))
    bot.send_message(m.chat.id, "Бот готов! Жми кнопку:", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data == "gen")
def gen(c):
    try: bot.answer_callback_query(c.id)
    except: pass
    name = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    mail = f"{name}@{DOMAIN}"
    bot.send_message(c.message.chat.id, f"✅ Твоя почта:\n`{mail}`", parse_mode="Markdown")

    def check():
        # Проверяем письма 15 минут
        for _ in range(60):
            time.sleep(15)
            try:
                r = requests.get(f"https://www.1secmail.com/api/v1/?action=getMessages&login={name}&domain={DOMAIN}").json()
                if r:
                    for msg in r:
                        f = requests.get(f"https://www.1secmail.com/api/v1/?action=readMessage&login={name}&domain={DOMAIN}&id={msg['id']}").json()
                        bot.send_message(c.message.chat.id, f"📩 ПИСЬМО!\n\nТема: {f['subject']}\n\n{f['textBody']}")
            except: pass

    threading.Thread(target=check, daemon=True).start()

if __name__ == "__main__":
    # Запускаем костыль для Рендера в отдельном потоке
    threading.Thread(target=run_health_check, daemon=True).start()
    # Запускаем бота
    bot.polling(none_stop=True)

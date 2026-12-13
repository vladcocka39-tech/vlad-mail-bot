import telebot, requests, threading, time, random, string

# Твой токен
TOKEN = '8495035688:AAECELz9uzrSU9v9lnmycIBBPSS7ACRDprk'
bot = telebot.TeleBot(TOKEN)
DOMAIN = "1secmail.com"

@bot.message_handler(commands=['start'])
def start(m):
    kb = telebot.types.InlineKeyboardMarkup()
    kb.add(telebot.types.InlineKeyboardButton("📧 Создать почту", callback_data="gen"))
    bot.send_message(m.chat.id, "Бот на Render запущен! Жми кнопку:", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data == "gen")
def gen(c):
    try:
        bot.answer_callback_query(c.id)
    except:
        pass
    
    name = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    mail = f"{name}@{DOMAIN}"
    bot.send_message(c.message.chat.id, f"Твоя почта: `{mail}`", parse_mode="Markdown")

    def check():
        # Проверяем почту в течение 10 минут
        for _ in range(40):
            time.sleep(15)
            try:
                r = requests.get(f"https://www.1secmail.com/api/v1/?action=getMessages&login={name}&domain={DOMAIN}").json()
                if r:
                    for msg in r:
                        f = requests.get(f"https://www.1secmail.com/api/v1/?action=readMessage&login={name}&domain={DOMAIN}&id={msg['id']}").json()
                        bot.send_message(c.message.chat.id, f"📩 ПИСЬМО!\n\nОт: {f['from']}\nТема: {f['subject']}\n\n{f['textBody']}")
            except: 
                pass
    threading.Thread(target=check, daemon=True).start()

# Запуск бота
if __name__ == "__main__":
    print("Бот запущен...")
    bot.infinity_polling()

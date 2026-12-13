import telebot, requests, threading, time, random, string

# Твой новый токен
TOKEN = '8495035688:AAGO9jlb1pGy3_zXrymFzmfCD0iysyxktoI' 
bot = telebot.TeleBot(TOKEN)
DOMAIN = "1secmail.com"

@bot.message_handler(commands=['start'])
def start(m):
    print(f"--- ПОЛУЧЕН СТАРТ ОТ {m.chat.id} ---")
    kb = telebot.types.InlineKeyboardMarkup()
    kb.add(telebot.types.InlineKeyboardButton("📧 Создать почту", callback_data="gen"))
    bot.send_message(m.chat.id, "Бот перезапущен с новым токеном! Жми кнопку:", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data == "gen")
def gen(c):
    print("--- КНОПКА НАЖАТА, ГЕНЕРИРУЮ... ---")
    try:
        bot.answer_callback_query(c.id, text="Почта создается...")
    except: pass
    
    name = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    mail = f"{name}@{DOMAIN}"
    bot.send_message(c.message.chat.id, f"✅ Твоя почта:\n`{mail}`", parse_mode="Markdown")

    def check():
        print(f"--- Начал проверку для {mail} ---")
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

if __name__ == "__main__":
    print("БОТ ЗАПУЩЕН И ГОТОВ К РАБОТЕ!")
    bot.polling(none_stop=True)

import telebot
import requests
import threading
import time
import random
import string

# Твой токен
TOKEN = '8495035688:AAECELz9uzrSU9v9lnmycIBBPSS7ACRDprk'
bot = telebot.TeleBot(TOKEN)
DOMAIN = "1secmail.com"

@bot.message_handler(commands=['start'])
def start(m):
    kb = telebot.types.InlineKeyboardMarkup()
    kb.add(telebot.types.InlineKeyboardButton("📧 Создать почту", callback_data="gen"))
    bot.send_message(m.chat.id, "Бот перезагружен и готов! Жми кнопку:", reply_markup=kb)

@bot.callback_query_handler(func=lambda c: c.data == "gen")
def gen(c):
    # Сначала пытаемся убрать "блеск" с кнопки
    try:
        bot.answer_callback_query(c.id, text="Генерирую почту...")
    except:
        pass
    
    name = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
    mail = f"{name}@{DOMAIN}"
    bot.send_message(c.message.chat.id, f"✅ Почта создана:\n\n`{mail}`", parse_mode="Markdown")

    def check():
        # Проверяем 10 минут
        for _ in range(40):
            time.sleep(15)
            try:
                url = f"https://www.1secmail.com/api/v1/?action=getMessages&login={name}&domain={DOMAIN}"
                r = requests.get(url).json()
                if r:
                    for msg in r:
                        msg_id = msg['id']
                        read_url = f"https://www.1secmail.com/api/v1/?action=readMessage&login={name}&domain={DOMAIN}&id={msg_id}"
                        f = requests.get(read_url).json()
                        text = f.get('textBody', 'Нет текста')
                        bot.send_message(c.message.chat.id, f"📩 НОВОЕ ПИСЬМО!\n\nОт: {f['from']}\nТема: {f['subject']}\n\n{text}")
            except:
                pass
    
    t = threading.Thread(target=check)
    t.daemon = True
    t.start()

if __name__ == "__main__":
    print("Старт бота...")
    bot.polling(none_stop=True, timeout=60)

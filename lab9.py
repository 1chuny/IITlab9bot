import telebot
import requests
from datetime import datetime, timezone
from prometheus_client import start_http_server, Counter

MESSAGE_COUNTER = Counter('telegram_messages_total', 'Total number of received Telegram messages')

start_http_server(9091)
print("Сервер метрик Prometheus запущено на http://127.0.0.1:9091/metrics")

TOKEN = 'TOKEN'
bot = telebot.TeleBot(TOKEN)
FLUENTD_URL = 'http://127.0.0.1:8080/telegram.logs'

@bot.message_handler(func=lambda message: True)
def handle_message(message):
    chat_id = message.chat.id
    text = message.text
    username = message.from_user.username or message.from_user.first_name or "Невідомий"

    MESSAGE_COUNTER.inc()

    log_data = {
        "level": "INFO",
        "app": "Python_Telegram_Bot",
        "user": username,
        "action": "incoming_message",
        "message_text": text,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }
    try:
        requests.post(FLUENTD_URL, json=log_data)
        print(f"[+] Лог та метрику оновлено. Повідомлення: \"{text}\"")
    except requests.exceptions.RequestException:
        print(f"[!] Fluentd недоступний, але метрику оновлено. Повідомлення: \"{text}\"")

    bot.send_message(chat_id, f"Повідомлення \"{text}\" оброблено! Метрики оновлено.")

print("Python Telegram-бот працює...")
bot.infinity_polling()
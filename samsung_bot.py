import telebot
import httpx
import base64
import io
from groq import Groq

TELEGRAM_TOKEN = "ВАШ_ТОКЕН_TELEGRAM"
GROQ_KEY = "ВАШ_КЛЮЧ_GROQ"

bot = telebot.TeleBot(TELEGRAM_TOKEN)
client = Groq(
    api_key=GROQ_KEY,
    http_client=httpx.Client(proxy="http://127.0.0.1:10808")
)

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "Привет! Отправь скриншот вопроса с вариантами ответов — отвечу! 📸")

@bot.message_handler(content_types=['photo'])
def handle_photo(message):
    bot.reply_to(message, "Анализирую вопрос... 🔍")
    file_info = bot.get_file(message.photo[-1].file_id)
    file_url = f"https://api.telegram.org/file/bot{TELEGRAM_TOKEN}/{file_info.file_path}"
    
    with httpx.Client(proxy="http://127.0.0.1:10808") as http:
        response = http.get(file_url)
        image_data = base64.b64encode(response.content).decode('utf-8')
    
    result = client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{image_data}"}
                    },
                    {
                        "type": "text",
                        "text": "На изображении вопрос теста с вариантами ответов. Укажи правильный ответ и кратко объясни почему на русском языке."
                    }
                ]
            }
        ]
    )
    bot.reply_to(message, result.choices[0].message.content)

@bot.message_handler(func=lambda m: True)
def handle_text(message):
    bot.reply_to(message, "Отправь скриншот с вопросом! 📸")

bot.polling()
import os

from dotenv import load_dotenv

load_dotenv()  # читает .env и кладёт значения в переменные окружения

BOT_TOKEN = os.getenv("BOT_TOKEN")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

SYSTEM_PROMPT = "Ты дружелюбный ассистент. Отвечай кратко и на языке пользователя."
MAX_HISTORY = 10  # сколько последних сообщений помнить

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN не найден. Проверьте файл .env")
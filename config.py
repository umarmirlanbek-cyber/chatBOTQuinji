import os

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BOT_TOKEN = os.getenv("BOT_TOKEN")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

DB_PATH = os.path.join(BASE_DIR, "bot.db")  # файл базы лежит рядом с config.py

SYSTEM_PROMPT = "Ты дружелюбный ассистент. Отвечай кратко и на языке пользователя."
MAX_HISTORY = 10  # сколько последних сообщений отправлять модели

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN не найден. Проверьте файл .env")
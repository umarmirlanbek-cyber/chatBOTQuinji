import os

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

BOT_TOKEN = os.getenv("BOT_TOKEN")
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:7b")

DB_PATH = os.path.join(BASE_DIR, "bot.db")

SYSTEM_PROMPT = """Ты полезный и дружелюбный ассистент.
Правила:
- Отвечай на том языке, на котором написал пользователь.
- Пиши грамотно, простыми и понятными предложениями.
- Названия технологий оставляй на латинице: Python, Django, FastAPI.
- Если не знаешь ответа, честно скажи об этом, ничего не выдумывай.
- Отвечай по делу, без лишних вступлений. Для объяснений приводи короткий пример."""

MAX_HISTORY = 10

MODEL_OPTIONS = {
    "temperature": 0.7,
    "top_p": 0.9,
    "top_k": 40,
    "num_predict": 400,
    "repeat_penalty": 1.1,
    "num_ctx": 4096,
}
KEEP_ALIVE = "30m"

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN не найден. Проверьте файл .env")
from aiogram import F, Router
from aiogram.enums import ChatAction
from aiogram.types import Message

from services import history, llm

router = Router()


def format_answer(candidates: list[dict]) -> str:
    lines = ["🎬 Возможные варианты:\n"]
    for i, c in enumerate(candidates, start=1):
        p = c["probability"]
        bar = "█" * (p // 10) + "░" * (10 - p // 10)
        year = f" ({c['year']})" if c["year"] else ""
        lines.append(f"{i}. {c['title']}{year}\n{bar} {p}%")
        if c["reason"]:
            lines.append(c["reason"])
        lines.append("")
    lines.append("Не то? Допиши детали следующим сообщением. /new — начать заново.")
    return "\n".join(lines)


# F.text.startswith("/") отсекает неизвестные команды
@router.message(F.text & ~F.text.startswith("/"))
async def on_text(message: Message):
    user_id = message.from_user.id

    # все сообщения пользователя складываются в одно описание: так работают уточнения
    history.add(user_id, "user", message.text)
    description = " ".join(
        m["content"] for m in history.get(user_id) if m["role"] == "user"
    )[:1500]

    wait = await message.answer("🔎 Ищу в интернете, это может занять до минуты...")
    await message.bot.send_chat_action(message.chat.id, ChatAction.TYPING)

    try:
        candidates = await llm.find_movies(description)
    except Exception as e:
        await wait.edit_text(f"Ошибка: {e}")
        return

    if not candidates:
        await wait.edit_text(
            "Ничего не нашёл 😕 Опиши подробнее: герои, сцены, год, страна, актёры."
        )
        return

    await wait.edit_text(format_answer(candidates))
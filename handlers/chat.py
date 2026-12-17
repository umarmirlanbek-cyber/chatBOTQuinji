from aiogram import F, Router
from aiogram.enums import ChatAction
from aiogram.types import Message

from services import llm
from services.censor import BlockedError

router = Router()


@router.message(F.text)
async def on_text(message: Message):
    await message.bot.send_chat_action(message.chat.id, ChatAction.TYPING)

    try:
        answer = await llm.ask(message.from_user.id, message.text)
    except BlockedError:
        await message.answer("Извините, я не могу обсуждать эту тему.")
        return
    except Exception as e:
        await message.answer(f"Ошибка при обращении к модели: {e}")
        return

    for i in range(0, len(answer), 4000):
        await message.answer(answer[i:i + 4000])
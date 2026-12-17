from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from services import history

router = Router()

TEXT = (
    "🎬 Забыл название фильма?\n\n"
    "Опиши сюжет так, как помнишь: герои, сцены, год, страна, актёры, что угодно. "
    "Я поищу в интернете и покажу самые вероятные варианты.\n\n"
    "Если вариант не подошёл, допиши детали следующим сообщением, и я учту их.\n"
    "/new — начать новый поиск"
)


@router.message(CommandStart())
async def cmd_start(message: Message):
    history.clear(message.from_user.id)
    await message.answer(TEXT)


@router.message(Command("new"))
async def cmd_new(message: Message):
    history.clear(message.from_user.id)
    await message.answer("Готово, начинаем заново. Опиши фильм, который ищешь.")
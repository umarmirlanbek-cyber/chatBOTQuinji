from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from services import history

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer("Привет! Напиши мне что-нибудь, а я отвечу с помощью LLM.")


@router.message(Command("reset"))
async def cmd_reset(message: Message):
    history.clear(message.from_user.id)
    await message.answer("История диалога очищена.")
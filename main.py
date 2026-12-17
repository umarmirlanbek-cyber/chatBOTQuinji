import asyncio
import logging

from aiogram import Bot, Dispatcher

import config
from handlers import chat, start
from services import history


async def main():
    logging.basicConfig(level=logging.INFO)

    history.init_db()  # создаём базу и таблицу, если их нет

    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher()

    dp.include_router(start.router)
    dp.include_router(chat.router)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
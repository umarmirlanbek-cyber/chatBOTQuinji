import asyncio
import logging

from aiogram import Bot, Dispatcher

import config
from handlers import chat, start


async def main():
    logging.basicConfig(level=logging.INFO)

    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher()

    # порядок важен: chat ловит любой текст, поэтому подключаем его последним
    dp.include_router(start.router)
    dp.include_router(chat.router)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
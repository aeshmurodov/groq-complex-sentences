# main.py
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

import config
import database
from handlers.admin_handlers import admin_router 
from handlers.user_handlers import user_router 

async def main():
    await database.init_db()

    # Change parse_mode back to HTML
    bot_properties = DefaultBotProperties(parse_mode=ParseMode.HTML)
    bot_instance = Bot(token=config.TELEGRAM_BOT_TOKEN, default=bot_properties)
    dp = Dispatcher()

    dp.include_router(admin_router)
    dp.include_router(user_router)

    try:
        await dp.start_polling(bot_instance)
    finally:
        await bot_instance.session.close()

if __name__ == "__main__":
    asyncio.run(main())
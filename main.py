import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher
from config import config
from database.db import db
from handlers import user, admin
from middlewares.sub_check import SubscriptionMiddleware

async def main():
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    
    # 1. Baza jadvallarini yaratish
    await db.create_tables()
    
    # 2. Botni sozlash
    bot = Bot(token=config.BOT_TOKEN)
    dp = Dispatcher()
    
    # 3. Middleware
    dp.message.middleware(SubscriptionMiddleware())
    dp.callback_query.middleware(SubscriptionMiddleware())

    # 4. Routerlar
    dp.include_router(admin.router)
    dp.include_router(user.router)

    print("🚀 Bot ishga tushdi...")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot to'xtatildi.")
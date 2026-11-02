# main.py

import asyncio 
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN, DATABASE_URL
from handlers import text_messages, media, start
from handlers.admin import router as admin_router
from database import db
from handlers.client import router as client_router
from middlewares.admin_tracker import AdminTrackerMiddleware
# from commands import set_commands

async def main():
    await db.connect(DATABASE_URL)
    
    bot = Bot(token=BOT_TOKEN)
    
    dp = Dispatcher()
    
    # подключение middleware ТОЛЬКО к админскому роутеру
    admin_router.message.middleware(AdminTrackerMiddleware())
    
    # подключение роутеров (порядок важен!)
    dp.include_router(start.router)  # без проверки прав
    dp.include_router(client_router) # без проверки прав
    dp.include_router(admin_router)  # с проверкой прав
    dp.include_router(media.router)
    dp.include_router(text_messages.router)
    
    await dp.start_polling(bot)
    
if __name__ == '__main__':
    asyncio.run(main())
# commands.py

from aiogram.types import BotCommand, BotCommandScopeDefault, BotCommandScopeChat
# from config import ADMIN_IDS
from database import db

async def set_commands(bot):
    # команды для клиентов
    client_commands = [
        BotCommand(command='start', description='Перезапуск бота'),
        BotCommand(command='help', description='Помощь')
    ]
    
    # команды для админов
    admin_commands = [
        BotCommand(command='start', description='Перезапуск бота'),
        BotCommand(command='client_mode', description='Переключиться в клиентский режим'),
        BotCommand(command='admin_mode', description='Вернуться в админ-панель'),
        BotCommand(command='add_admin', description='Добавить админа'),
        BotCommand(command='remove_admin', description='Удалить админа')
    ]
    
    # получение список всех пользователей из users
    users = await db.get_all_users()
    
    for user in users:
        tg_id = user['tg_id']
        if await db.is_admin(tg_id):
            await bot.set_my_commands(
                commands=admin_commands,
                scope=BotCommandScopeChat(chat_id=tg_id)
            )
        else:
            await bot.set_my_commands(
                commands=client_commands,
                scope=BotCommandScopeChat(chat_id=tg_id)
            )
    
    # установка команды по умолчанию (для новых пользователей)
    await bot.set_my_commands(
        commands=client_commands,
        scope=BotCommandScopeDefault()
    )
# handlers/start.py
# обработчик команды /start

from aiogram import Bot, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message
from aiogram.fsm.context import FSMContext 
from texts import get_greeting, ClientMessages, AdminMessages
from keyboards.client.common import reply_keyboard as client_reply_keyboard
from keyboards.admin.common import reply_keyboard as admin_reply_keyboard
# from config import ADMIN_IDS
from database import db
from commands import set_commands

router = Router()

@router.message(CommandStart())
async def start_handler(message: Message, state: FSMContext, bot: Bot):
    await state.clear()
    
    # добавление пользователя в базу, если его нет
    await db.add_user_if_not_exists(message.from_user.id)
    
    greeting = get_greeting()
    
    if not await db.is_admin(message.from_user.id):
        username = message.from_user.first_name or message.from_user.username or 'пользователь'
        
        await message.answer( 
            text=ClientMessages.START.format(greeting=greeting, username=username),
            parse_mode='HTML', 
            reply_markup=client_reply_keyboard
        )
    else:
        username = message.from_user.first_name or message.from_user.username or 'админ'
        await message.answer(
            text=AdminMessages.START.format(greeting=greeting, username=username),
            parse_mode='HTML', 
            reply_markup=admin_reply_keyboard
        )
        
    # обновление команд для пользователя
    await set_commands(bot)
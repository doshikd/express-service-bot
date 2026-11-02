# handlers/admin/common.py

from aiogram import Router, F
from aiogram.types import Message
# from config import ADMIN_IDS
from keyboards.admin.common import reply_keyboard
from texts import get_greeting, AdminMessages, ClientMessages
from database import db


router = Router()

        
# главное меню админа
@router.message(F.text == 'Админ-панель')
async def admin_panel(message: Message):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    greeting = get_greeting()
    username = message.from_user.first_name or message.from_user.username or 'админ'
    await message.answer(
        text=AdminMessages.START.format(greeting=greeting, username=username),
        parse_mode='HTML', 
        reply_markup=reply_keyboard
    )

'''        
# возврат в главное меню
@router.message(F.text == '🔙 Назад')
async def back_to_main_menu(message: Message):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN)
    
    await message.answer(
        text=BACK,
        reply_markup=reply_keyboard
    )
'''
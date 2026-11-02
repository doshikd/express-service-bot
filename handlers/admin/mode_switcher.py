# handlers/admin/mode_switcher.py

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext 
from keyboards.client.common import reply_keyboard as client_reply_keyboard
from keyboards.admin.common import reply_keyboard as admin_reply_keyboard
# from config import ADMIN_IDS
from texts import AdminMessages, ClientMessages
from database import db

router = Router()

@router.message(Command('client_mode'))
async def switch_to_client_mode(message: Message, state: FSMContext):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    await state.clear()
    await message.answer(
        text=AdminMessages.MODE_SWITCHER['client_mode'],
        parse_mode='HTML',
        reply_markup=client_reply_keyboard
    )
        
@router.message(Command('admin_mode'))
async def switch_to_admin_mode(message: Message, state: FSMContext):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    await state.clear()
    await message.answer(
        text=AdminMessages.MODE_SWITCHER['admin_mode'],
        parse_mode='HTML',
        reply_markup=admin_reply_keyboard
    )
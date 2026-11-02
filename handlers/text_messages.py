# handlers/text_messages.py
# обработчик ВСЕХ текстовых сообщений

from aiogram import Router, F
from aiogram.types import Message
from texts import ClientMessages
from keyboards.client.common import reply_keyboard as client_reply_keyboard
from keyboards.admin.common import reply_keyboard as admin_reply_keyboard
from database import db

router = Router()

@router.message(F.text)
async def handle_all_text_messages(message: Message):
    if not await db.is_admin(message.from_user.id):
        await message.answer(text=ClientMessages.ERRORS, parse_mode='HTML', reply_markup=client_reply_keyboard)
    else:
        await message.answer(text=ClientMessages.ERRORS, parse_mode='HTML', reply_markup=admin_reply_keyboard)
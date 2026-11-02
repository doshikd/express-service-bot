# handlers/client/service.py
# обработчики сервиса

from aiogram import Router, F
from aiogram.types import Message
from texts import ClientMessages

router = Router()

@router.message(F.text == 'ℹ️ Информация о сервисе')    
async def service_info(message: Message):
    await message.answer(
        text=ClientMessages.SERVICE_INFO,
        parse_mode='HTML',
        disable_web_page_preview=False,
    )
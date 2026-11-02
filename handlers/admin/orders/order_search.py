# handlers/admin/orders/order_search.py
# обработчики поиска заявок

from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from database import db 
# from config import ADMIN_IDS
from states.admin.orders import OrdersStates
from keyboards.admin.common import reply_keyboard
from texts import BACK, ORDER_NOT_FOUND, INVALID_PHONE, AdminMessages, ClientMessages
from .common import send_order_message

router = Router()

@router.message(F.text == '🔍 Поиск заявки')
async def search_order_start(message: Message, state: FSMContext):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    await state.set_state(OrdersStates.SEARCH_ORDER)
    await message.answer(
        text=AdminMessages.ORDERS['tracking_start'],
        parse_mode='HTML', 
        reply_markup=ReplyKeyboardRemove()
    )
        
@router.message(OrdersStates.SEARCH_ORDER, F.text)
async def handle_search_input(message: Message, state: FSMContext):
    user_input = message.text.strip()
    
    try:
        # если введён телефон
        if user_input.startswith(('+', '7', '8', '9')):
            phone = db.normalize_phone(user_input)
            orders = await db.get_orders_history_by_phone(phone)
            
            if not orders:
                await message.answer(text=AdminMessages.ORDERS['orders_not_found'], parse_mode='HTML', reply_markup=reply_keyboard)
                await state.clear()
                return
            
            # отправка всех найденных заявок
            for order in orders:
                await send_order_message(message, order)
            
        # если введён номер заявки
        else:
            order = await db.get_order_by_number(user_input)
            if not order:
                await message.answer(text=ORDER_NOT_FOUND, parse_mode='HTML', reply_markup=reply_keyboard)
                await state.clear()
                return
            
            await send_order_message(message, order)
        
        await state.clear()
        await message.answer(
            text=BACK,
            parse_mode='HTML', 
            reply_markup=reply_keyboard
        )
        
    except ValueError:
        await message.answer(text=INVALID_PHONE, parse_mode='HTML', reply_markup=reply_keyboard)
        await state.clear()
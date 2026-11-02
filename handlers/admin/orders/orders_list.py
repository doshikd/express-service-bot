# handlers/admin/orders/orders_list.py
# обработчики список заявок (фильтров)

from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from database import db 
# from config import ADMIN_IDS
from keyboards.admin.orders_filter import orders_filter_keyboard
from keyboards.admin.common import reply_keyboard
from texts import AdminMessages, ClientMessages, BACK
from .common import send_order_message
from states.admin.orders import OrdersStates

router = Router()
    
# просмотр заявок
@router.message(F.text == '📋 Просмотр списка заявок')
async def show_orders_menu(message: Message, state: FSMContext):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    await state.set_state(OrdersStates.VIEWING_ORDERS)
    await message.answer(
        text=AdminMessages.ORDERS['filter_choice'],
        parse_mode='HTML', 
        reply_markup=orders_filter_keyboard
    )
        
# обработка фильтров заявок
@router.message(OrdersStates.VIEWING_ORDERS, F.text.in_(["🆕 Новые", "🛠 В работе", "✅ Завершённые", "❌ Отказы"]))
async def show_orders_by_status(message: Message, state: FSMContext):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    # ВАЖНО: установка состояния снова, чтобы оно было активно
    await state.set_state(OrdersStates.VIEWING_ORDERS)
    
    status_groups = {
        "🆕 Новые": ["new"],  # только новые
        "🛠 В работе": ["in_diagnostics", "in_repair", "waiting_to_be_issued"],  # все статусы "в работе"
        "✅ Завершённые": ["issued"], # только завершённые
        "❌ Отказы": ["failure"] 
    }
        
    statuses = status_groups[message.text]
    orders = await db.get_orders_by_statuses(statuses)
        
    if not orders:
        await message.answer(text=AdminMessages.ORDERS['no_orders'], parse_mode='HTML', reply_markup=orders_filter_keyboard)
        return 
        
    # await state.update_data(current_filter=message.text)
        
    for order in orders: 
        await send_order_message(message, order)
        
@router.message(OrdersStates.VIEWING_ORDERS, F.text == '🔙 Назад')
async def back_to_main_menu(message: Message, state: FSMContext):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    await state.clear()
    
    await message.answer(
        text=BACK,
        parse_mode='HTML', 
        reply_markup=reply_keyboard
    )
    
@router.message(OrdersStates.VIEWING_ORDERS, F.text)
async def handle_invalid_filter_input(message: Message):
    await message.answer(
        text=AdminMessages.INVALID_FILTER_CHOICE,
        parse_mode='HTML', 
        reply_markup=orders_filter_keyboard
    )
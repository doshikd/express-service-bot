# handlers/client/tracking.py

from aiogram import Router, F, Bot
from aiogram.types import Message, ReplyKeyboardRemove, CallbackQuery
from aiogram.fsm.context import FSMContext 
from database import db 
from texts import ClientMessages, STATUSES, INVALID_PHONE, ORDER_NOT_FOUND, BACK
from keyboards.client.common import reply_keyboard
from states.client.tracking import TrackingOrder
from .common import send_order_with_media_option, handle_media_view, handle_back_to_order

# обработка часовых поясов
import pytz
MOSCOW_TZ = pytz.timezone("Europe/Moscow")

router = Router()

def format_datetime_for_client(dt):
    """формирование datetime с учётом московского часового пояса для клиентской части"""
    if dt:
        if dt.tzinfo is None:
            # если datetime "naive", приписывается Москву
            aware_dt = dt.replace(tzinfo=MOSCOW_TZ)
        else:
            # если уже "aware", конвертируется в московское время
            aware_dt = dt.astimezone(MOSCOW_TZ)
        return aware_dt.strftime('%d.%m.%Y')
    return "N/A"

@router.message(F.text == '🔍 Отслеживание статуса ремонта')
async def track_repair_start(message: Message, state: FSMContext):
    await state.set_state(TrackingOrder.TRACKING_ORDER)
    await message.answer(
        ClientMessages.TRACKING['start'],
        parse_mode='HTML', 
        reply_markup=ReplyKeyboardRemove()
    )
    
@router.message(TrackingOrder.TRACKING_ORDER, F.text)
async def handle_tracking_input(message: Message, state: FSMContext):
    user_input = message.text.strip()
    
    try:
        if user_input.startswith(('+', '7', '8', '9')):  # телефон
            phone = db.normalize_phone(user_input)
            orders = await db.get_active_orders_by_phone(phone)
        
            if not orders:
                await message.answer(ClientMessages.TRACKING['no_orders'], parse_mode='HTML', reply_markup=reply_keyboard)
                await state.clear()
                return
            
            await message.answer(ClientMessages.TRACKING['orders_header'], parse_mode='HTML', reply_markup=reply_keyboard)
        
            for order in orders:
                original_text = ClientMessages.TRACKING['order_details'].format(
                    order_number=order['order_number'],
                    status_text=STATUSES.get(order['status_code'], STATUSES['unknown']),
                    date=format_datetime_for_client(order['created_at']), # использование специальной функции
                    device=f"{order['device_type']} {order['brand']} {order['model']}"
                )
                
                await send_order_with_media_option(message, order, original_text)
            
            await state.clear()
            
        else:  # номер заявки
            order = await db.get_order_by_number(user_input)
            if not order:
                await message.answer(ORDER_NOT_FOUND, parse_mode='HTML', reply_markup=reply_keyboard)
                await state.clear()
                return
            
            original_text = ClientMessages.TRACKING['single_order'].format(
                order_number=order['order_number'],
                status_text=STATUSES.get(order['status_code'], STATUSES['unknown']),
                date=format_datetime_for_client(order['created_at']), # использование специальной функции
                device=f"{order['device_type']} {order['brand']} {order['model']}"
            )
            
            await send_order_with_media_option(message, order, original_text)
            await state.clear()
            await message.answer(
                text=BACK,
                parse_mode='HTML', 
                reply_markup=reply_keyboard  # возврат главного меню
            )
    
    except ValueError:
        await message.answer(INVALID_PHONE, parse_mode='HTML', reply_markup=reply_keyboard)
        await state.clear()
        
@router.callback_query(F.data.startswith('client_view_media_'))
async def view_order_media(callback: CallbackQuery, bot: Bot, state: FSMContext):
    await handle_media_view(callback, bot, state)

@router.callback_query(F.data.startswith('client_back_to_order_'))
async def back_to_order(callback: CallbackQuery, bot: Bot, state: FSMContext):
    await handle_back_to_order(callback, bot, state)
# handlers/client/history.py

from aiogram import Router, F, Bot
from aiogram.types import Message, ReplyKeyboardRemove, CallbackQuery
from aiogram.fsm.context import FSMContext 
from database import db 
from texts import ClientMessages, STATUSES, INVALID_PHONE
from keyboards.client.common import reply_keyboard
from states.client.history import HistoryState
from .common import send_order_with_media_option, handle_media_view, handle_back_to_order

# обработка часовых поясов
import pytz
MOSCOW_TZ = pytz.timezone("Europe/Moscow")

router = Router()

def format_datetime_for_client(dt):
    """форматирование datetime с учётом московского часового пояса для клиентской части"""
    if dt:
        if dt.tzinfo is None:
            # если datetime "naive", приписывается Москва
            aware_dt = dt.replace(tzinfo=MOSCOW_TZ)
        else:
            # если уже "aware", конвертируется в московское время
            aware_dt = dt.astimezone(MOSCOW_TZ)
        return aware_dt.strftime('%d.%m.%Y')
    return "N/A"

@router.message(F.text == '⌛️ История заявок')
async def history_start(message: Message, state: FSMContext):
    await state.set_state(HistoryState.ENTER_PHONE)
    await message.answer(
        text=ClientMessages.HISTORY['start'],
        parse_mode='HTML', 
        reply_markup=ReplyKeyboardRemove()
    )
    
@router.message(HistoryState.ENTER_PHONE, F.text)
async def handle_history_phone(message: Message, state: FSMContext):
    try:
        phone = db.normalize_phone(message.text)
        orders = await db.get_orders_history_by_phone(phone)
        
        if not orders:
            await message.answer(ClientMessages.HISTORY['no_orders'], parse_mode='HTML', reply_markup=reply_keyboard)
            await state.clear()
            return 
        
        await message.answer(ClientMessages.HISTORY['orders_history'], parse_mode='HTML', reply_markup=reply_keyboard)

        for order in orders:
            completed_date = (
                format_datetime_for_client(order['completed_at']) # использование специальной функции
                if order['completed_at']
                else ClientMessages.HISTORY['not_completed']
            )
            original_text = ClientMessages.HISTORY['order_info'].format(
                order_number=order['order_number'],
                device_type=order['device_type'],
                brand=order['brand'],
                model=order['model'],
                status=STATUSES.get(order['status_code'], STATUSES['unknown']),
                created_date=format_datetime_for_client(order['created_at']), # использование специальной функции
                completed_date=completed_date
            )
            
            await send_order_with_media_option(message, order, original_text)
                
        await state.clear()
        
    except ValueError:
        await message.answer(INVALID_PHONE, parse_mode='HTML', reply_markup=reply_keyboard)
        await state.clear()
        
@router.callback_query(F.data.startswith('client_view_media_'))
async def view_order_media(callback: CallbackQuery, bot: Bot, state: FSMContext):
    await handle_media_view(callback, bot, state)

@router.callback_query(F.data.startswith('client_back_to_order_'))
async def back_to_order(callback: CallbackQuery, bot: Bot, state: FSMContext):
    await handle_back_to_order(callback, bot, state)
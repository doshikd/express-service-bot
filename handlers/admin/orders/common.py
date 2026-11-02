# handlers/admin/orders/common.py
# общие обработчики заявок

from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from texts import AdminMessages, STATUSES

# обработка часовых поясов
import pytz
MOSCOW_TZ = pytz.timezone("Europe/Moscow")

def format_datetime_for_admin(dt):
    """форматирование datetime с учётом московского часового пояса для админской части"""
    if dt:
        if dt.tzinfo is None:
            # если datetime "naive", приписывается Москва
            aware_dt = dt.replace(tzinfo=MOSCOW_TZ)
        else:
            # если уже "aware", конвертируется в московское время
            aware_dt = dt.astimezone(MOSCOW_TZ)
        return aware_dt.strftime('%d.%m.%Y')
    return "N/A"

def create_order_keyboard(order: dict):
    # создание клавиатуры для заявки
    builder = InlineKeyboardBuilder()
    
    if order['status_code'] not in ['issued', 'failure']:
        builder.button(text="✏️ Изменить статус", callback_data=f"change_status_{order['id']}")
        builder.button(text="✅ Завершить", callback_data=f"complete_{order['id']}", style="success")
        builder.button(text="📨 Ответить", callback_data=f"reply_{order['id']}")
    
    builder.button(text="❌ Удалить", callback_data=f"delete_{order['id']}", style="danger")
    
    if order.get('media_ids') and len(order['media_ids']) > 0:
        builder.button(text='🖼 Просмотреть вложения', callback_data=f'admin_view_media_{order["id"]}')
    
    builder.adjust(2)
    return builder

def format_order_text(order: dict):
    status_text = STATUSES.get(order['status_code'], STATUSES['unknown'])
    
    # форматирование текста заявки
    order_text = AdminMessages.ORDERS['order_details'].format(
        order_number=order['order_number'],
        device_type=order['device_type'],
        brand=order['brand'],
        model=order['model'],
        problem=order['problem'],
        client_name=order['client_name'],
        client_phone=order['client_phone'],
        status=status_text,
        created_at=format_datetime_for_admin(order['created_at']) # использование специальной функции
    )

    if order['status_code'] == 'issued':
        order_text += AdminMessages.ORDERS['order_details_completed'].format(
            completed_at=format_datetime_for_admin(order['completed_at']) # использование специальной функции
        )
    
    return order_text

async def send_order_message(message: Message | CallbackQuery, order: dict):
    # отправка сообщения с заявкой
    builder = create_order_keyboard(order)
    text = format_order_text(order)
    
    if isinstance(message, Message):
        return await message.answer(
            text=text,
            parse_mode='HTML',
            reply_markup=builder.as_markup()
        )
    else:
        try:
            await message.message.edit_text(
                text=text,
                parse_mode='HTML',
                reply_markup=builder.as_markup()
            )
        except:
            await message.message.delete()
            await message.message.answer(
                text=text,
                parse_mode='HTML',
                reply_markup=builder.as_markup()
            )
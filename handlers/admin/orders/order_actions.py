# handlers/admin/orders/order_actions.py
# обработчики действий с заявками (статусы, удаление)

from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery, InputMediaPhoto, InputMediaVideo, Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
import asyncio
from database import db 
from texts import AdminMessages, STATUSES
from .common import send_order_message, create_order_keyboard, format_order_text
from utils.album_buffer import add_to_album_buffer
# from config import ADMIN_IDS
from states.admin.orders import OrdersStates
from keyboards.client.common import reply_keyboard

router = Router()

# меню изменения статуса
@router.callback_query(F.data.startswith('change_status_'))
async def change_status_menu(callback: CallbackQuery):
    order_id = int(callback.data.split('_')[2])
    
    builder = InlineKeyboardBuilder()
    builder.button(text="🔧 В диагностике", callback_data=f"set_status_{order_id}_in_diagnostics")
    builder.button(text="🛠 В ремонте", callback_data=f"set_status_{order_id}_in_repair")
    builder.button(text="⏳ Ожидает выдачи", callback_data=f"set_status_{order_id}_waiting_to_be_issued")
    builder.button(text="❌ Отказ", callback_data=f"set_status_{order_id}_failure")
    builder.button(text="🔙 Назад", callback_data=f"back_from_status_{order_id}")
    
    builder.adjust(2)
    
    await callback.message.edit_reply_markup(reply_markup=builder.as_markup())
    await callback.answer()
    
# обработка изменения статуса
@router.callback_query(F.data.startswith('set_status_'))
async def set_status(callback: CallbackQuery, bot: Bot):
    parts = callback.data.split('_')
    order_id = int(parts[2])
    new_status = '_'.join(parts[3:]) # объединение оставшихся частей
    
    # получение текущего статуса перед обновлением
    current_order = await db.get_order_by_id(order_id)
    current_status = current_order['status_code']
    
    # если статус не изменился - просто обновление сообщения
    if current_status == new_status:
        await callback.message.edit_reply_markup(
            reply_markup=create_order_keyboard(current_order).as_markup()
        )
        await callback.answer(AdminMessages.ORDERS['not_change_order_status'])
        return
    
    await db.update_order_status(order_id, new_status)
    
    # получение ОБНОВЛЁННЫХ данных заказа после изменения статуса
    updated_order = await db.get_order_by_id(order_id)
    
    # обновление сообщения с новым статусом
    await callback.message.edit_text(
        text=format_order_text(updated_order),
        reply_markup=create_order_keyboard(updated_order).as_markup(),
        parse_mode='HTML'
    )

    # получение текста статуса
    status_text = STATUSES.get(new_status, STATUSES['unknown'])
    
    notification_sent = True
    # ПОПЫТКА ОТПРАВИТЬ СООБЩЕНИЕ КЛИЕНТУ 
    try:
        await bot.send_message(
            chat_id=updated_order['client_id'],
            text=AdminMessages.ORDERS['change_status'].format(
                order_number=updated_order['order_number'], 
                status=status_text
            ),
            parse_mode='HTML',
        )
    except Exception as e:
        notification_sent = False
        await callback.answer(AdminMessages.ORDERS['status_update'] + '\n' + AdminMessages.ORDERS['invalid_order_completed_message'].format(e=e), show_alert=True, parse_mode='HTML')
        
    if notification_sent: # Проверяем, не был ли callback.answer() вызван выше
        await callback.answer(AdminMessages.ORDERS['status_update'])
    
# удаление заявки
@router.callback_query(F.data.startswith('delete_'))
async def delete_order(callback: CallbackQuery):
    order_id = int(callback.data.split('_')[1])
    
    # получение данных заявки перед удалением (для сохранения форматирования)
    order = await db.get_order_by_id(order_id)
    formatted_text = format_order_text(order) 
    
    await db.delete_order(order_id)
    
    await callback.message.edit_text(
        text=f"{formatted_text}\n\n{AdminMessages.ORDERS['del_order']}",
        parse_mode='HTML',
        reply_markup=None
    )
    
    # подтверждение удаления без возврата в главное меню
    await callback.answer(AdminMessages.ORDERS['del_order_completed'], parse_mode='HTML')
    
# завершение заявки
@router.callback_query(F.data.startswith('complete_'))
async def complete_order(callback: CallbackQuery, bot: Bot):
    order_id = int(callback.data.split('_')[1])  
    
    await db.update_order_status(order_id, 'issued')
    order = await db.get_order_by_id(order_id)
    
    # флаг для отслеживания успешности отправки уведомлений
    notifications_sent = True
    
    try:
        # отправка уведомления о завершении заявки
        await bot.send_message(
            chat_id=order['client_id'],
            text=AdminMessages.ORDERS['order_completed_message'].format(
                order_number=order['order_number']
            ),
            parse_mode='HTML',
        )
        
        # ожидание 3 секунды перед отправкой оценки
        await asyncio.sleep(3)
        
        # создание клавиатуры для оценки
        rating_builder = InlineKeyboardBuilder()
        rating_builder.button(text="1 😠", callback_data=f"rate_{order_id}_1")
        rating_builder.button(text="2 ☹️", callback_data=f"rate_{order_id}_2")
        rating_builder.button(text="3 😐", callback_data=f"rate_{order_id}_3")
        rating_builder.button(text="4 🙂", callback_data=f"rate_{order_id}_4")
        rating_builder.button(text="5 😍", callback_data=f"rate_{order_id}_5")
        rating_builder.adjust(5)
        
        # отправка запроса на оценку
        await bot.send_message(
            chat_id=order['client_id'],
            text=AdminMessages.ORDERS['rating_request'],
            parse_mode='HTML',
            disable_web_page_preview=True,
            reply_markup=rating_builder.as_markup(),
        )
        
    except Exception as e:
        notifications_sent = False
        await callback.answer(text=AdminMessages.ORDERS['order_completed'] + '\n' + AdminMessages.ORDERS['invalid_order_completed_message'].format(e=e), show_alert=True, parse_mode='HTML')
        
    # обновление сообщения с заявкой
    await send_order_message(callback, order)
    
    if notifications_sent:
        await callback.answer(AdminMessages.ORDERS['order_completed'], parse_mode='HTML')
    
@router.callback_query(F.data.startswith('rate_'))
async def process_rating(callback: CallbackQuery, state: FSMContext):
    parts = callback.data.split('_')
    order_id = int(parts[1])
    rating = int(parts[2])
    
    # сохранение оценки в бд
    await db.save_rating(order_id, rating)
    
    try:
        await callback.message.delete()
    except Exception:
        pass
    
    if rating <= 3:
        # для низких оценок (1-3)
        skip_keyboard = ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="⏭ Пропустить")]], 
            resize_keyboard=True,
            # one_time_keyboard=True # Клавиатура скроется после нажатия
        )
        
        await callback.message.answer(
            text=AdminMessages.ORDERS['rating_thanks_low'].format(rating=rating),
            parse_mode='HTML',
            reply_markup=skip_keyboard, 
        )
        
        await state.set_state(OrdersStates.WAITING_FOR_FEEDBACK)
        await state.update_data(
            order_id=order_id, 
            media_messages=[],
        )
    else:
        # для высоких оценок (4-5)
        await callback.message.answer(
            text=AdminMessages.ORDERS['rating_thanks_high'].format(rating=rating),
            parse_mode='HTML',
            disable_web_page_preview=True,
        )

    await callback.answer()

async def send_feedback_to_admins(bot: Bot, order_number: str, feedback_text: str, client_username: str, media_messages: list = None):
    """отправка отзыва всем администраторам"""
    admin_message = AdminMessages.ORDERS['feedback_order'].format(
        order_number=order_number, 
        client_username=client_username,
        message=feedback_text,
    )
    
    admins = await db.get_admins()
    if not admins:
        return
    
    for admin in admins:
        try:
            if media_messages:
                # создание медиа-группы
                media_group = []
                for idx, msg in enumerate(media_messages):
                    caption = admin_message if idx == 0 else None
                    
                    if msg.photo:
                        media = InputMediaPhoto(
                            media=msg.photo[-1].file_id,
                            caption=caption,
                            parse_mode='HTML',
                        )
                    elif msg.video:
                        media = InputMediaVideo(
                            media=msg.video.file_id,
                            caption=caption,
                            parse_mode='HTML',
                        )
                    else:
                        continue
                    media_group.append(media)
                
                if len(media_group) == 1:
                    # для одного медиа отправка отдельно
                    media = media_group[0]
                    if isinstance(media, InputMediaPhoto):
                        await bot.send_photo(
                            chat_id=admin['admin_id'],
                            photo=media.media,
                            caption=media.caption,
                            parse_mode='HTML',
                        )
                    else:
                        await bot.send_video(
                            chat_id=admin['admin_id'],
                            video=media.media,
                            caption=media.caption,
                            parse_mode='HTML',
                        )
                else:
                    # для группы медиа отправка как медиа-группы
                    await bot.send_media_group(
                        chat_id=admin['admin_id'],
                        media=media_group
                    )
            else:
                # только текст
                await bot.send_message(
                    chat_id=admin['admin_id'],
                    text=admin_message,
                    parse_mode='HTML',
                )
        except Exception:
            pass

async def process_feedback_completion(message: Message, state: FSMContext, bot: Bot, feedback_text: str, media_messages: list = None):
    """обработка завершения отзыва"""
    data = await state.get_data()
    order_id = data['order_id']
    
    client_username = "Неизвестный пользователь" # значение по умолчанию
    try:
        client_id = await db.get_client_id_by_order_id(order_id)
        if client_id:
            # получение информации о пользователе из Telegram
            chat = await bot.get_chat(client_id)
            client_username = chat.username
    except Exception:
        pass
        
    try:
        # сохранение в БД
        await db.save_feedback(order_id, feedback_text)
        
        # отправка админам
        order_number = await db.get_order_number(order_id)
        await send_feedback_to_admins(bot, order_number, feedback_text, client_username, media_messages)
        
        # отправка подтверждения пользователю
        await message.answer(
            text=AdminMessages.ORDERS['feedback_thanks'],
            parse_mode='HTML', 
            reply_markup=reply_keyboard)
        
    except Exception as e:
        await message.answer(text=AdminMessages.ORDERS['invalid_feedback'].format(e=str(e)), parse_mode='HTML')
    
    finally:
        await state.clear()
    
# обработчик альбома медиа 
@router.message(OrdersStates.WAITING_FOR_FEEDBACK, F.media_group_id)
async def handle_feedback_album(message: Message, state: FSMContext, bot: Bot):
    album = await add_to_album_buffer(message.media_group_id, message)
    
    if not album: 
        return  # альбом еще не собран

    feedback_text = album[0].caption if album[0].caption else 'Клиент оставил отзыв с медиа'
    
    # обработчик завершения отзыва
    await process_feedback_completion(message, state, bot, feedback_text, album)

# обработчик для одиночного медиа
@router.message(OrdersStates.WAITING_FOR_FEEDBACK, (F.photo | F.video) & ~F.media_group_id)
async def handle_feedback_single_media(message: Message, state: FSMContext, bot: Bot):
    feedback_text = message.caption or message.text or 'Клиент оставил отзыв с медиа'
    
    # обработка завершения отзыва
    await process_feedback_completion(message, state, bot, feedback_text, [message])

@router.message(OrdersStates.WAITING_FOR_FEEDBACK, F.text == "⏭ Пропустить")
async def handle_skip_feedback_text(message: Message, state: FSMContext):
    # отправка сообщения о пропуске
    await message.answer(
        text=AdminMessages.ORDERS['skip_feedback_thanks'],
        parse_mode='HTML', 
        reply_markup=reply_keyboard
    )
    
    await state.clear()

# обработчик только для текста
@router.message(OrdersStates.WAITING_FOR_FEEDBACK, F.text)
async def handle_feedback_text_only(message: Message, state: FSMContext, bot: Bot):
    feedback_text = message.text or 'Клиент оставил текстовый отзыв'
    
    # обработка завершения отзыва
    await process_feedback_completion(message, state, bot, feedback_text)
    
@router.callback_query(F.data.startswith('back_from_status_'))
async def back_from_status(callback: CallbackQuery, state: FSMContext):
    order_id = int(callback.data.split('_')[3])
    
    # получение актуальных данных заявки
    order = await db.get_order_by_id(order_id)
    
    # просто редактирование текущего сообщение с возвратом оригинальных кнопок
    await callback.message.edit_reply_markup(
        reply_markup=create_order_keyboard(order).as_markup()
    )
    
    await state.clear()
    
    await callback.answer()
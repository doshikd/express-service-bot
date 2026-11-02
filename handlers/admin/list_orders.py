# handlers/admin/list_orders.py
from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove, InputMediaPhoto, InputMediaVideo, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
import asyncio
from database import db 
from config import ADMIN_IDS
from states.admin.orders import ListOrdersStates
from keyboards.admin.common import reply_keyboard as admin_reply_keyboard
from keyboards.client.common import reply_keyboard as client_reply_keyboard
from keyboards.admin.orders_filter import orders_filter_keyboard
from texts import AdminMessages, STATUSES, BACK
from utils.album_buffer import add_to_album_buffer

async def mark_order_as_processed(bot: Bot, chat_id: int, message_id: int, original_text: str, action: str = None, status: str = None):
    # получение базового текста без всех возможных отметок
    base_text = original_text.split('\n\n📩 <b>Ответ отправлен</b>')[0]
    base_text = base_text.split('\n\n🔄 Статус изменён')[0]
    base_text = base_text.split('\n\n✅ <b>Заявка завершена</b>')[0]
    base_text = base_text.split('\n\n❌ <b>Заявка удалена</b>')[0]
    
    # добавление соответствующей отметки
    marks = {
        'change_status': f'\n\n🔄 Статус изменён на: <b>{STATUSES.get(status, status)}</b>',
        'complete': '\n\n✅ <b>Заявка завершена</b>',
        'reply': '\n\n📩 <b>Ответ отправлен</b>',
        'delete': '\n\n❌ <b>Заявка удалена</b>'
    }
    
    for marker in ['📩 <b>Ответ отправлен</b>', '🔄 Статус изменён', '✅ <b>Заявка завершена</b>', '❌ <b>Заявка удалена</b>']:
        original_text = original_text.split(f'\n\n{marker}')[0]
    base_text = original_text.strip()

    updated_text = f'{base_text}{marks.get(action, "\n\n✔️ <b>Выполнено</b>")}'
    
    try:
        await bot.edit_message_text(
            text=updated_text,
            chat_id=chat_id,
            message_id=message_id,
            parse_mode='HTML',
            reply_markup=None
        )
        return True, updated_text
    except Exception:
        return False, updated_text
    
async def restore_order_with_buttons(bot: Bot, chat_id: int, order: dict, original_text: str):
    builder = InlineKeyboardBuilder()
    
    if order['status_code'] != 'issued':
        builder.button(text="✏️ Изменить статус", callback_data=f"change_status_{order['id']}")
        builder.button(text="✅ Завершить", callback_data=f"complete_{order['id']}", style="success")
 
    builder.button(text="❌ Удалить", callback_data=f"delete_{order['id']}", style="danger")
    builder.button(text="📨 Ответить", callback_data=f"reply_{order['id']}")
    
    if order.get('media_ids') and len(order['media_ids']) > 0:
        builder.button(text='🖼 Просмотреть вложения', callback_data=f'view_media_{order['id']}')
        
    builder.adjust(2)
    
    # удаление предыдущих отметок об ответах из текста
    for marker in ['📩 <b>Ответ отправлен</b>', '🔄 Статус изменён', '✅ <b>Заявка завершена</b>', '❌ <b>Заявка удалена</b>']:
        original_text = original_text.split(f'\n\n{marker}')[0]
    clean_text = original_text
    
    await bot.send_message(
        chat_id=chat_id,
        text=clean_text,
        parse_mode='HTML',
        reply_markup=builder.as_markup()
    )

router = Router()
    
# просмотр заявок
@router.message(F.text == '📋 Просмотр списка заявок')
async def show_orders_menu(message: Message):
    if message.from_user.id in ADMIN_IDS:
        await message.answer(
            text=AdminMessages.LIST_ORDERS['filter_choice'],
            reply_markup=orders_filter_keyboard
        )
        
# обработка фильтров заявок
@router.message(F.text.in_(["🆕 Новые", "🛠 В работе", "✅ Завершённые"]))
async def show_orders_by_status(message: Message, state: FSMContext):
    status_groups = {
        "🆕 Новые": ["new"],  # только новые
        "🛠 В работе": ["in_diagnostics", "in_repair", "waiting_to_be_issued"],  # все статусы "в работе"
        "✅ Завершённые": ["issued"]  # только завершённые
    }
    
    statuses = status_groups[message.text]
    orders = await db.get_orders_by_statuses(statuses)
    
    if not orders:
        await message.answer(text=AdminMessages.LIST_ORDERS['no_orders'])
        return 
    
    await state.update_data(current_filter=message.text)
    
    for order in orders: 
        await send_order_message(message, order)
        
async def send_order_message(message: Message | CallbackQuery, order: dict, from_search: bool = False):
        builder = InlineKeyboardBuilder()
        # разные клавиатуры в зависимости от статуса
        if order['status_code'] != 'issued':
            builder.button(text="✏️ Изменить статус", callback_data=f"change_status_{order['id']}")
            builder.button(text="✅ Завершить", callback_data=f"complete_{order['id']}", style="success")
            builder.button(text="📨 Ответить", callback_data=f"reply_{order['id']}")
 
        builder.button(text="❌ Удалить", callback_data=f"delete_{order['id']}", style="danger")
        
        # добавление кнопки просмотра медиа, если есть вложения
        if order.get('media_ids') and len(order['media_ids']) > 0:
            builder.button(text='🖼 Просмотреть вложения', callback_data=f'view_media_{order['id']}')
            
        # выравнивание кнопок
        builder.adjust(2) # по 2 кнопки в ряд
         
        order_text = AdminMessages.LIST_ORDERS['order_details'].format(
            order_number=order['order_number'],
            device_type=order['device_type'],
            brand=order['brand'],
            model=order['model'],
            problem=order['problem'],
            client_name=order['client_name'],
            client_phone=order['client_phone'],
            status=order['status'],
            created_at=order['created_at'].strftime('%d.%m.%Y')
        )

        # для завершённых заявок добавление даты завершения
        if order['status_code'] == 'issued':
            order_text += AdminMessages.LIST_ORDERS['order_details_completed'].format(
                completed_at=order['completed_at'].strftime('%d.%m.%Y')
            )
        
        if isinstance(message, Message):
            await message.answer(
                text=order_text,
                parse_mode='HTML',
                reply_markup=builder.as_markup()
            )
        else:
            await message.message.edit_text(
                text=order_text,
                parse_mode='HTML',
                reply_markup=builder.as_markup()
            )
        
# просмотр медиа
@router.callback_query(F.data.startswith('view_media_'))
async def view_order_media(callback: CallbackQuery, bot: Bot, state: FSMContext):
    order_id = int(callback.data.split('_')[2])
    order = await db.get_order_by_id(order_id) 
    
    # ответ на callback, чтобы убрать "часики" ??
    await callback.answer()
    
    # сохранение данных о заявке
    await state.update_data(
        order_message_id=callback.message.message_id,
        order_chat_id=callback.message.chat.id,
        original_text=callback.message.text
    )
    
    # удаление сообщения с заявкой
    await bot.delete_message(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id
    )
    
    # создание медиа-группы
    media_group = []
    media_groups_ids = [] # для хранения id сообщений медиа-группы
    
    for media_id in order['media_ids']:
        if media_id.startswith('AgAC'):  # префикс для фото
            media_group.append(InputMediaPhoto(media=media_id))
        elif media_id.startswith('BAAC'):  # префикс для видео
            media_group.append(InputMediaVideo(media=media_id))
            
    if not media_group:
        msg = await callback.message.answer(text=AdminMessages.LIST_ORDERS['no_media'])
        await asyncio.sleep(2)
        await msg.delete()
        return
    
    # добавление подписи к первому медиа
    media_group[0].caption = AdminMessages.LIST_ORDERS['media_caption'].format(order_number=order['order_number'])
    
    try:
        if len(media_group) == 1:
            if isinstance(media_group[0], InputMediaPhoto):
                msg = await bot.send_photo(
                    chat_id=callback.message.chat.id,
                    photo=media_group[0].media,
                    caption=media_group[0].caption
                )
            else:
                msg = await bot.send_video(
                    chat_id=callback.message.chat.id,
                    video=media_group[0].media,
                    caption=media_group[0].caption
                )
                
            media_groups_ids.append(msg.media_group_id)
                
            # добавление кнопки к сообщению
            builder = InlineKeyboardBuilder()
            builder.button(text='🔙 К заявке', callback_data=f'order_detail_{order_id}')
                
            await msg.edit_reply_markup(
                reply_markup=builder.as_markup()
            )
                
        else:
            sent_message = await bot.send_media_group(
                chat_id=callback.message.chat.id,
                media=media_group
            )
                
            media_groups_ids.extend([m.message_id for m in sent_message])    
                
            # Отправляем кнопку отдельным сообщением
            builder = InlineKeyboardBuilder()
            builder.button(text='🔙 К заявке', callback_data=f'order_detail_{order_id}')
                
            msg = await callback.message.answer(
                text=AdminMessages.LIST_ORDERS['back'],
                reply_markup=builder.as_markup()
            )
            media_groups_ids.append(msg.message_id)
            
        # сохранение id сообщений медиа-группы
        await state.update_data(media_groups_ids=media_groups_ids)
            
    except Exception as e:
        await callback.message.answer(AdminMessages.LIST_ORDERS['invalid_media'].format(e=e))
    
# возврат к деталям заявки
@router.callback_query(F.data.startswith('order_detail_'))
async def back_to_order_detail(callback: CallbackQuery, bot: Bot, state: FSMContext):
    data = await state.get_data()
    order_id = int(callback.data.split('_')[2])
    order = await db.get_order_by_id(order_id)
    
    await bot.delete_message(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id
    )
        
    # удаление медиа-группы (если есть)
    if 'media_groups_ids' in data:
        for msg_id in data['media_groups_ids']:
            try:
                await bot.delete_message(
                chat_id=callback.message.chat.id,
                message_id=msg_id
                )
            except:
                continue
    
    builder = InlineKeyboardBuilder()
    # разные клавиатуры в зависимости от статуса
    if order['status_code'] != 'issued':
        builder.button(text="✏️ Изменить статус", callback_data=f"change_status_{order['id']}")
        builder.button(text="✅ Завершить", callback_data=f"complete_{order['id']}", style="success")
        builder.button(text="📨 Ответить", callback_data=f"reply_{order['id']}")
 
    builder.button(text="❌ Удалить", callback_data=f"delete_{order['id']}", style="danger")
    
    if order.get('media_ids') and len(order['media_ids']) > 0:
        builder.button(text='🖼 Просмотреть вложения', callback_data=f'view_media_{order['id']}')
        
    builder.adjust(2)
    
    await bot.send_message(
        chat_id=data['order_chat_id'],
        text=data['original_text'],
        parse_mode='HTML',
        reply_markup=builder.as_markup()
    )
    
    await callback.answer()
        
# меню изменения статуса
@router.callback_query(F.data.startswith('change_status_'))
async def change_status_menu(callback: CallbackQuery):
    order_id = int(callback.data.split('_')[2])
    
    builder = InlineKeyboardBuilder()
    builder.button(text="🔧 В диагностике", callback_data=f"set_status_{order_id}_in_diagnostics")
    builder.button(text="🛠 В ремонте", callback_data=f"set_status_{order_id}_in_repair")
    builder.button(text="⏳ Ожидает выдачи", callback_data=f"set_status_{order_id}_waiting_to_be_issued")
    builder.button(text="❌ Отказ", callback_data=f"set_status_{order_id}_failure")
    builder.button(text="🔙 Назад", callback_data=f"order_detail_{order_id}")
    
    builder.adjust(2)
    
    await callback.message.edit_reply_markup(reply_markup=builder.as_markup())
    await callback.answer()
    
# обработка изменения статуса
@router.callback_query(F.data.startswith('set_status_'))
async def set_status(callback: CallbackQuery, bot: Bot):
    parts = callback.data.split('_')
    order_id = int(parts[2])
    new_status = '_'.join(parts[3:]) # объединение оставшихся частей
    
    await mark_order_as_processed(
        bot,
        callback.message.chat.id,
        callback.message.message_id,
        callback.message.text,
        'change_status',
        new_status
    )
    
    await db.update_order_status(order_id, new_status)
    order = await db.get_order_by_id(order_id)
    
    # получение текста статуса
    status_text = STATUSES.get(new_status, STATUSES['unknown'])
    
    await bot.send_message(
        chat_id=order['client_id'],
        text=AdminMessages.LIST_ORDERS['change_status'].format(
            order_number=order['order_number'], 
            status=status_text
        ),
        parse_mode='HTML',
    )
    
    await callback.answer(AdminMessages.LIST_ORDERS['status_update'])
    
# ответ клиенту
@router.callback_query(F.data.startswith('reply_'))
async def reply_to_client(callback: CallbackQuery, state: FSMContext, bot: Bot):
    order_id = int(callback.data.split('_')[1])
    order = await db.get_order_by_id(order_id)
    
    data = await state.get_data()
    
    # удаление предыдущего сообщения с фильтрами
    if 'current_filter_message_id' in data:
        await bot.delete_message(
            chat_id=callback.message.chat.id,
            message_id=data['current_filter_message_id']
        )
    
    # удаление сообщения с заявкой
    await bot.delete_message(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id
    )
    
    # сохранение данных для восстановления после ответа
    await state.update_data(
        order_id=order_id,
        original_text=callback.message.text, # оригинальный текст без отметок
        original_message_id=callback.message.message_id,
    )
    
    # отправка сообщения с призывом написать ответ
    msg = await callback.message.answer(
        text=AdminMessages.LIST_ORDERS['message_client'].format(order_number=order['order_number']),
        parse_mode='HTML',
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text='❌ Отменить ответ', style='danger')]],
            resize_keyboard=True
        )
    )
    
    await state.update_data(reply_message_id=msg.message_id)
    await state.set_state(ListOrdersStates.REPLY_TO_ORDER)
    await callback.answer()
    
# обработка отмены ответа
@router.message(F.text == '❌ Отменить ответ', ListOrdersStates.REPLY_TO_ORDER)
async def cancel_reply(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    order_id = data['order_id']
    
    # удаление сообщения с инструкцией 
    if 'reply_message_id' in data:
        await bot.delete_message(
            chat_id=message.chat.id,
            message_id=data['reply_message_id']
        )
    
    # удаляем сообщение с инструкцией 
    order = await db.get_order_by_id(order_id)
    await send_order_message(message, order)
    
    await state.clear()
    
@router.message(ListOrdersStates.REPLY_TO_ORDER, F.media_group_id)
async def handle_media_album(message: Message, state: FSMContext, bot: Bot):
    """Обработка альбома медиа"""
    album = await add_to_album_buffer(message.media_group_id, message)
    if not album:
        return
        
    data = await state.get_data()
    order_id = data['order_id']
    order = await db.get_order_by_id(order_id)
    
    media_group = []
    caption = AdminMessages.LIST_ORDERS['admin_message'].format(
        order_number=order['order_number'],
        message=message.caption or "Администратор отправил вложения"
    )
    
    for idx, msg in enumerate(album):
        if msg.photo:
            media = InputMediaPhoto(
                media=msg.photo[-1].file_id,
                caption=caption if idx == 0 else None,
                parse_mode='HTML'
            )
        elif msg.video:
            media = InputMediaVideo(
                media=msg.video.file_id,
                caption=caption if idx == 0 else None,
                parse_mode='HTML'
            )
        else:
            continue
        media_group.append(media)
    
    try:
        if len(media_group) == 1:
            if isinstance(media_group[0], InputMediaPhoto):
                await bot.send_photo(
                    chat_id=order['client_id'],
                    photo=media_group[0].media,
                    caption=media_group[0].caption,
                )
            else:
                await bot.send_video(
                    chat_id=order['client_id'],
                    video=media_group[0].media,
                    caption=media_group[0].caption,
                )
        else:
            await bot.send_media_group(
                chat_id=order['client_id'],
                media=media_group
            )
        
        await finalize_reply(bot, message.chat.id, order, data['original_text'], state)
        
    except Exception as e:
        await message.answer(
            text=AdminMessages.LIST_ORDERS['invalid_admin_message'].format(e=e),
            reply_markup=admin_reply_keyboard
        )
    
    await state.clear()

@router.message(ListOrdersStates.REPLY_TO_ORDER, (F.photo | F.video) & ~F.media_group_id)
async def handle_single_media(message: Message, state: FSMContext, bot: Bot):
    """Обработка одиночного медиа"""
    data = await state.get_data()
    order_id = data['order_id']
    order = await db.get_order_by_id(order_id)
   
    caption = AdminMessages.LIST_ORDERS['admin_message'].format(
        order_number=order['order_number'],
        message=message.caption or "Администратор отправил вложение"
    )
    
    try:
        if message.photo:
            await bot.send_photo(
                chat_id=order['client_id'],
                photo=message.photo[-1].file_id,
                caption=caption,
                parse_mode='HTML'
            )
        elif message.video:
            await bot.send_video(
                chat_id=order['client_id'],
                video=message.video.file_id,
                caption=caption,
                parse_mode='HTML'
            )
        
        await finalize_reply(bot, message.chat.id, order, data['original_text'], state)
        
    except Exception as e:
        await message.answer(
            text=AdminMessages.LIST_ORDERS['invalid_admin_message'].format(e=e),
            reply_markup=admin_reply_keyboard
        )
    
    await state.clear()

@router.message(ListOrdersStates.REPLY_TO_ORDER, F.text)
async def handle_text_reply(message: Message, state: FSMContext, bot: Bot):
    """Обработка текстового ответа"""
    data = await state.get_data()
    order_id = data['order_id']
    order = await db.get_order_by_id(order_id)
    
    try:
        await bot.send_message(
            chat_id=order['client_id'],
            text=AdminMessages.LIST_ORDERS['admin_message'].format(
                order_number=order['order_number'],
                message=message.text
            ),
            parse_mode='HTML'
        )
        
        await finalize_reply(bot, message.chat.id, order, data['original_text'], state)
        
    except Exception as e:
        await message.answer(
            text=AdminMessages.LIST_ORDERS['invalid_admin_message'].format(e=e),
            reply_markup=admin_reply_keyboard
        )
    
    await state.clear()

async def finalize_reply(bot: Bot, chat_id: int, order: dict, original_text: str, state: FSMContext):
    data = await state.get_data()
    
    # 1. Удаляем предыдущее сообщение с фильтрами (если есть)
    if 'current_filter_message_id' in data:
        await bot.delete_message(
            chat_id=chat_id,
            message_id=data['current_filter_message_id']
        )
    
    # 2. Обновляем сообщение с заявкой
    success, updated_text = await mark_order_as_processed(
        bot,
        chat_id,
        data['original_message_id'],
        original_text,
        'reply'
    )
    
    # 3. Если не удалось отредактировать - создаем новое сообщение
    if not success:
        builder = InlineKeyboardBuilder()
        if order['status_code'] != 'issued':
            builder.button(text="✏️ Изменить статус", callback_data=f"change_status_{order['id']}")
            builder.button(text="✅ Завершить", callback_data=f"complete_{order['id']}", style="success")
        
        builder.button(text="❌ Удалить", callback_data=f"delete_{order['id']}", style="danger")
        builder.button(text="📨 Ответить", callback_data=f"reply_{order['id']}")
        
        if order.get('media_ids'):
            builder.button(text='🖼 Просмотреть вложения', callback_data=f'view_media_{order["id"]}')
        
        builder.adjust(2)
        
        await bot.send_message(
            chat_id=chat_id,
            text=updated_text,
            parse_mode='HTML',
            reply_markup=builder.as_markup()
        )
    
    # 4. Отправляем новое сообщение с фильтрами
    msg = await bot.send_message(
        chat_id=chat_id,
        text=AdminMessages.LIST_ORDERS['filter_choice'],
        reply_markup=orders_filter_keyboard
    )
    
    # 5. Сохраняем ID нового сообщения с фильтрами
    await state.update_data(
        current_filter_message_id=msg.message_id,
        current_order_text=updated_text
    )
    
# удаление заявки
@router.callback_query(F.data.startswith('delete_'))
async def delete_order(callback: CallbackQuery, bot: Bot):
    order_id = int(callback.data.split('_')[1])
    
    await mark_order_as_processed(
        bot,
        callback.message.chat.id,
        callback.message.message_id,
        callback.message.text,
        'delete'
    )
    
    await db.delete_order(order_id)
    
    # подтверждение удаления без возврата в главное меню
    await callback.answer(AdminMessages.LIST_ORDERS['del_order_completed'])
    
# завершение заявки
@router.callback_query(F.data.startswith('complete_'))
async def complete_order(callback: CallbackQuery, bot: Bot, state: FSMContext):
    order_id = int(callback.data.split('_')[1])
    
    await mark_order_as_processed(
        bot,
        callback.message.chat.id,
        callback.message.message_id,
        callback.message.text,
        'complete'
    )
    
    await db.update_order_status(order_id, 'issued')
    order = await db.get_order_by_id(order_id)
    
    try:
        # отправка уведомления о завершении заявки
        await bot.send_message(
            chat_id=order['client_id'],
            text=AdminMessages.LIST_ORDERS['order_completed_message'].format(
                order_number=order['order_number']
            ),
            parse_mode='HTML'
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
            text=AdminMessages.LIST_ORDERS['rating_request'],
            parse_mode='HTML',
            disable_web_page_preview=True,
            reply_markup=rating_builder.as_markup()
        )
        
    except Exception as e:
        await callback.message.answer(text=AdminMessages.LIST_ORDERS['invalid_order_completed_message'].format(e=e))
        
    await callback.answer(AdminMessages.LIST_ORDERS['order_completed'])
    
@router.callback_query(F.data.startswith('rate_'))
async def process_rating(callback: CallbackQuery, state: FSMContext):
    parts = callback.data.split('_')
    order_id = int(parts[1])
    rating = int(parts[2])
    
    # сохранение оценки в бд
    await db.save_rating(order_id, rating)
    
    if rating <= 3:
        # для низких оценок (1-3)
        builder = InlineKeyboardBuilder()
        builder.button(text="⏭ Пропустить", callback_data="skip_feedback")
        
        msg = await callback.message.edit_text(
            text=AdminMessages.LIST_ORDERS['rating_thanks_low'].format(rating=rating),
            parse_mode='HTML',
            reply_markup=builder.as_markup()
        )
        
        await state.set_state(ListOrdersStates.WAITING_FOR_FEEDBACK)
        await state.update_data(
            order_id=order_id, 
            media_messages=[],
            feedback_message_id=msg.message_id)
    else:
        # для высоких оценок (4-5)
        await callback.message.edit_text(
            text=AdminMessages.LIST_ORDERS['rating_thanks_high'].format(rating=rating),
            parse_mode='HTML',
            disable_web_page_preview=True
        )

    await callback.answer()
    
@router.message(ListOrdersStates.WAITING_FOR_FEEDBACK)
async def handle_feedback(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    order_id = data['order_id']
    order_number = await db.get_order_number(order_id)
    feedback_message_id = data.get('feedback_message_id')
    
    if feedback_message_id:
        await bot.edit_message_reply_markup(
            chat_id=message.chat.id,
            message_id=feedback_message_id,
            reply_markup=None
        )
    
    # обработка медиа
    album = []
    
    if message.media_group_id:
        album = await add_to_album_buffer(message.media_group_id, message)
        if album is None:
            return
    elif message.photo or message.video:
        album = [message]
        
    try:
        feedback_text = message.text or message.caption or 'Клиент оставил отзыв с медиа'
        
        # сохранение текста отзыва в бд
        await db.save_feedback(order_id, feedback_text)
    
        # формирование сообщения для администратора
        admin_message = AdminMessages.LIST_ORDERS['feedback_order'].format(
            order_number=order_number,
            message=feedback_text
        )
        
        if album:
            # отправка медиа админам
            media_group = []
            for idx, msg in enumerate(album):
                caption = admin_message if idx == 0 else None 
                if msg.photo:
                    media = InputMediaPhoto(
                        media=msg.photo[-1].file_id,
                        caption=caption,
                        parse_mode='HTML'
                    )
                elif msg.video:
                    media = InputMediaVideo(
                        media=msg.video.file_id,
                        caption=caption,
                        parse_mode='HTML'
                    )
                else:
                    continue 
                media_group.append(media)
                
            for admin_id in ADMIN_IDS:
                if len(media_group) == 1:
                    media = media_group[0]
                    if isinstance(media, InputMediaPhoto):
                        await bot.send_photo(
                            chat_id=admin_id,
                            photo=media.media,
                            caption=media.caption,
                            parse_mode='HTML'
                        )
                    else:
                        await bot.send_video(
                            chat_id=admin_id,
                            video=media.media,
                            caption=media.caption,
                            parse_mode='HTML'
                        )
                else:
                    await bot.send_media_group(
                        chat_id=admin_id,
                        media=media_group
                    )
                    
        else:
            # отправка только текста админам
            for admin_id in ADMIN_IDS:
                await bot.send_message(
                    chat_id=admin_id,
                    text=admin_message,
                    parse_mode='HTML'
                )
        
        await message.answer(text=AdminMessages.LIST_ORDERS['feedback_thanks'])
        
    except Exception as e:
        await message.answer(text=AdminMessages.LIST_ORDERS['invalid_feedback'].format(e=e))
        
    await state.clear()
    
@router.callback_query(F.data == 'skip_feedback', ListOrdersStates.WAITING_FOR_FEEDBACK)
async def handle_skip_feedback(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        text=AdminMessages.LIST_ORDERS['skip_feedback_thanks'], 
        reply_markup=None)
    
    await state.clear()
    await callback.answer()
    
@router.message(F.text == '🔍 Поиск заявки')
async def search_order_start(message: Message, state: FSMContext):
    if message.from_user.id in ADMIN_IDS:
        await state.set_state(ListOrdersStates.SEARCH_ORDER)
        await message.answer(
            text='🔍 Введите номер заявки (например, Z-0101-1) или номер телефона клиента',
            reply_markup=ReplyKeyboardRemove()
        )
        
@router.message(ListOrdersStates.SEARCH_ORDER, F.text)
async def handle_search_input(message: Message, state: FSMContext):
    user_input = message.text.strip()
    
    try:
        # Если введён телефон
        if user_input.startswith(('+', '7', '8', '9')):
            phone = db.normalize_phone(user_input)
            orders = await db.get_orders_history_by_phone(phone)
            
            if not orders:
                await message.answer("🚫 Заявок по этому телефону не найдено", reply_markup=admin_reply_keyboard)
                await state.clear()
                return
            
            # Отправляем все найденные заявки
            for order in orders:
                await send_order_message(message, order)
            
        # Если введён номер заявки
        else:
            order = await db.get_order_by_number(user_input)
            if not order:
                await message.answer("❌ Заявка не найдена. Проверьте правильность номера", reply_markup=admin_reply_keyboard)
                await state.clear()
                return
            
            await send_order_message(message, order)
        
        await state.clear()
        await message.answer(
            text=BACK,
            reply_markup=admin_reply_keyboard
        )
        
    except ValueError:
        await message.answer("📵 Неверный формат телефона. Пример: +79161234567", reply_markup=admin_reply_keyboard)
        await state.clear()
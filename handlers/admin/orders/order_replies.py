# handlers/admin/orders/order_replies.py

from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton, InputMediaPhoto, InputMediaVideo
from aiogram.fsm.context import FSMContext
from database import db 
from states.admin.orders import OrdersStates
from keyboards.admin.common import reply_keyboard
from keyboards.admin.orders_filter import orders_filter_keyboard
from texts import AdminMessages, ClientMessages
from utils.album_buffer import add_to_album_buffer
from .common import send_order_message

router = Router()

# ответ клиенту
@router.callback_query(F.data.startswith('reply_'))
async def reply_to_client(callback: CallbackQuery, state: FSMContext, bot: Bot):
    order_id = int(callback.data.split('_')[1])
    order = await db.get_order_by_id(order_id)
    
    # СОХРАНЕНИЕ ТЕКУЩЕГО СОСТОЯНИЯ КАК СТРОКИ
    current_state = await state.get_state()
    
    # сохранение данных для восстановления после ответа
    await state.update_data(
        order_id=order_id,
        original_text=callback.message.text, # оригинальный текст без отметок
        original_message_id=callback.message.message_id,
        chat_id=callback.message.chat.id,
        came_from_state=current_state # сохранение исходного состояния (строки)
    )
    
    # определение контекста (из поиска или списка)
    reply_state = (
        OrdersStates.REPLY_FROM_SEARCH 
        if current_state == OrdersStates.SEARCH_ORDER.state 
        else OrdersStates.REPLY_FROM_LIST
    )
    
    # удаление сообщения с заявкой
    await bot.delete_message(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id
    )
    
    # отправка сообщения с призывом написать ответ
    msg = await callback.message.answer(
        text=AdminMessages.ORDERS['message_client'].format(order_number=order['order_number']),
        parse_mode='HTML',
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text='❌ Отменить ответ', style='danger')]],
            resize_keyboard=True
        )
    )
    
    await state.update_data(reply_message_id=msg.message_id)
    await state.set_state(reply_state) # установка определённого состояния
    await callback.answer()
    
# обработка отмены ответа
@router.message(F.text == '❌ Отменить ответ', OrdersStates.REPLY_FROM_SEARCH)
@router.message(F.text == '❌ Отменить ответ', OrdersStates.REPLY_FROM_LIST)
async def cancel_reply(message: Message, state: FSMContext, bot: Bot):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    data = await state.get_data()
    order_id = data['order_id']
    came_from_state = data.get('came_from_state')
    
    # удаление сообщения с инструкцией 
    if 'reply_message_id' in data:
        await bot.delete_message(
            chat_id=message.chat.id,
            message_id=data['reply_message_id']
        )

    order = await db.get_order_by_id(order_id)
    # восстановление заявки 
    await send_order_message(message, order)
    
    # ПРАВИЛЬНОЕ определение клавиатуры
    reply_markup = reply_keyboard  # по умолчанию главное меню
    
    # если пришли из поиска - главное меню, если из списка - фильтры
    if came_from_state == OrdersStates.SEARCH_ORDER.state:
        reply_markup = reply_keyboard
    elif came_from_state == OrdersStates.VIEWING_ORDERS.state:
        reply_markup = orders_filter_keyboard
    
    await message.answer(
        text=AdminMessages.ORDERS['feedback_canceled'],
        parse_mode='HTML', 
        reply_markup=reply_markup
    )
    
    await state.clear()
    
    # ВОССТАНОВЛЕНИЕ ИСХОДНОГО СОСТОЯНИЯ
    if came_from_state:
        await state.set_state(came_from_state)
    else:
        await state.clear()

@router.message(OrdersStates.REPLY_FROM_SEARCH, F.media_group_id)
@router.message(OrdersStates.REPLY_FROM_LIST, F.media_group_id)
async def handle_media_album(message: Message, state: FSMContext, bot: Bot):
    # обработка альбома медиа
    album = await add_to_album_buffer(message.media_group_id, message)
    if not album:
        return
        
    data = await state.get_data()
    order = await db.get_order_by_id(data['order_id'])
    
    media_group = []
    caption = AdminMessages.ORDERS['admin_message'].format(
        order_number=order['order_number'],
        message=message.caption or "Ответ от администратора"
    )
    
    media_message_ids = []
    
    for idx, msg in enumerate(album):
        media_message_ids.append(msg.message_id)
        
        if msg.photo:
            media = InputMediaPhoto(
                media=msg.photo[-1].file_id,
                caption=caption if idx == 0 else None,
                parse_mode='HTML',
            )
        elif msg.video:
            media = InputMediaVideo(
                media=msg.video.file_id,
                caption=caption if idx == 0 else None,
                parse_mode='HTML', 
            )
        else:
            continue
        media_group.append(media)
        
    await state.update_data(media_message_ids=media_message_ids)
    
    message_sent = False # флаг успешной отправки
    error_message = ''
    
    try:
        if len(media_group) == 1:
            if isinstance(media_group[0], InputMediaPhoto):
                await bot.send_photo(
                    chat_id=order['client_id'],
                    photo=media_group[0].media,
                    caption=media_group[0].caption,
                    parse_mode='HTML', 
                )
            else:
                await bot.send_video(
                    chat_id=order['client_id'],
                    video=media_group[0].media,
                    caption=media_group[0].caption,
                    parse_mode='HTML',
                )
        else:
            await bot.send_media_group(
                chat_id=order['client_id'],
                media=media_group,
            )
            
        message_sent = True # успешно отправлено
        
    except Exception as e:
        message_sent = False
        error_message = f'{e}'
        
    await finish_reply_process(message, state, bot, success=message_sent, error_details=error_message)

@router.message(OrdersStates.REPLY_FROM_SEARCH, (F.photo | F.video) & ~F.media_group_id)
@router.message(OrdersStates.REPLY_FROM_LIST, (F.photo | F.video) & ~F.media_group_id)
async def handle_single_media(message: Message, state: FSMContext, bot: Bot):
    # обработка одиночного медиа
    data = await state.get_data()
    order = await db.get_order_by_id(data['order_id'])
   
    caption = AdminMessages.ORDERS['admin_message'].format(
        order_number=order['order_number'],
        message=message.caption or "Ответ от администратора"
    )
    
    await state.update_data(media_message_ids=[message.message_id])
    
    message_sent = False 
    error_message = ''
    
    try:
        if message.photo:
            await bot.send_photo(
                chat_id=order['client_id'],
                photo=message.photo[-1].file_id,
                caption=caption,
                parse_mode='HTML',
            )
        elif message.video:
            await bot.send_video(
                chat_id=order['client_id'],
                video=message.video.file_id,
                caption=caption,
                parse_mode='HTML',
            )
        message_sent = True
        
    except Exception as e:
        message_sent = False 
        error_message = f'{e}'
        
    await finish_reply_process(message, state, bot, success=message_sent, error_details=error_message)

@router.message(OrdersStates.REPLY_FROM_SEARCH, F.text)
@router.message(OrdersStates.REPLY_FROM_LIST, F.text)
async def handle_text_reply(message: Message, state: FSMContext, bot: Bot):
    # обработка текстового ответа
    data = await state.get_data()
    order = await db.get_order_by_id(data['order_id'])
    
    message_sent = False 
    error_message = ''
    
    try:
        await bot.send_message(
            chat_id=order['client_id'],
            text=AdminMessages.ORDERS['admin_message'].format(
                order_number=order['order_number'],
                message=message.text
            ),
            parse_mode='HTML',
        )
        message_sent = True
        
    except Exception as e:
        message_sent = False 
        error_message = f'{e}'
        
    await finish_reply_process(message, state, bot, success=message_sent, error_details=error_message)

async def finish_reply_process(message: Message, state: FSMContext, bot: Bot, success: bool = True, error_details: str = ""):
    # завершение процесса ответа
    data = await state.get_data()
    came_from_state = data.get('came_from_state')
    
    # удаление сообщения с запросом ответа
    if 'reply_message_id' in data:
        try:
            await bot.delete_message(
                chat_id=message.chat.id,
                message_id=data['reply_message_id']
            )
        except:
            pass
    
    # удаление всех сообщений медиагруппы (если есть)
    if 'media_message_ids' in data:
        for msg_id in data['media_message_ids']:
            try:
                await bot.delete_message(
                    chat_id=message.chat.id,
                    message_id=msg_id
                )
            except:
                pass
    
    order = await db.get_order_by_id(data['order_id'])
    # восстановление заявки
    await send_order_message(message, order)
    
    # ПРАВИЛЬНОЕ определение клавиатуры
    reply_markup = reply_keyboard  # по умолчанию главное меню
    
    if came_from_state == OrdersStates.SEARCH_ORDER.state:
        reply_markup = reply_keyboard
    elif came_from_state == OrdersStates.VIEWING_ORDERS.state:
        reply_markup = orders_filter_keyboard
    
    # отправка сообщения о результате
    if success: 
        await message.answer(
            AdminMessages.ORDERS['feedback_sent'],
            parse_mode='HTML', 
            reply_markup=reply_markup
        ) # success_msg
    else:
        await message.answer(
            text=AdminMessages.ORDERS['invalid_feedback_sent'].format(e=error_details),
            parse_mode='HTML', 
            reply_markup=reply_markup
        )
        
    # ВОССТАНОВЛЕНИЕ ИСХОДНОГО СОСТОЯНИЯ
    if came_from_state:
        await state.set_state(came_from_state)
    else:
        await state.clear()
    
    '''
    # Удаляем сообщение об успехе через 3 сек, если это из списка
    if current_state == ListOrdersStates.REPLY_FROM_LIST.state:
        await asyncio.sleep(3)
        try:
            await success_msg.delete()
        except:
            pass
    '''
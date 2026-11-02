# handlers/admin/orders/order_media.py
# обработчики работы с медиа

from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery, InputMediaPhoto, InputMediaVideo
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder
from database import db 
from texts import AdminMessages, INVALID_MEDIA
from .common import create_order_keyboard, format_order_text

router = Router()

# просмотр медиа
@router.callback_query(F.data.startswith('admin_view_media_'))
async def view_order_media(callback: CallbackQuery, bot: Bot, state: FSMContext):
    order_id = int(callback.data.split('_')[-1])
    order = await db.get_order_by_id(order_id) 
    
    # ответ на callback, чтобы убрать "часики" ??
    await callback.answer()
    
    # сохранение данных конкретной заявки в словаре с ключом по order_id
    current_data = await state.get_data()
    orders_data = current_data.get('orders_data', {})
    
    orders_data[order_id] = {
        'original_text': format_order_text(order),
        'original_markup': create_order_keyboard(order).as_markup(),
        'message_id': callback.message.message_id,
        'media_group_ids': [] # хранение id только для этой связки 
    }
    
    # сохранение данных о заявке
    await state.update_data(orders_data=orders_data)
    
    # удаление сообщения с заявкой
    await bot.delete_message(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id
    )
    
    # создание медиа-группы
    media_group = []
    
    for media_id in order['media_ids']:
        if media_id.startswith('AgAC'):  # префикс для фото
            media_group.append(InputMediaPhoto(media=media_id))
        elif media_id.startswith('BAAC'):  # префикс для видео
            media_group.append(InputMediaVideo(media=media_id))
    
    '''        
    if not media_group:
        msg = await callback.message.answer(text=AdminMessages.ORDERS['no_media'])
        await asyncio.sleep(2)
        await msg.delete()
        return
    '''
    
    # добавление подписи к первому медиа
    media_group[0].caption = AdminMessages.ORDERS['media_caption'].format(order_number=order['order_number'])
    
    try:
        if len(media_group) == 1:
            if isinstance(media_group[0], InputMediaPhoto):
                msg = await bot.send_photo(
                    chat_id=callback.message.chat.id,
                    photo=media_group[0].media,
                    caption=media_group[0].caption,
                    parse_mode='HTML'
                )
            else:
                msg = await bot.send_video(
                    chat_id=callback.message.chat.id,
                    video=media_group[0].media,
                    caption=media_group[0].caption,
                    parse_mode='HTML'
                )
                
            # сохранение message_id медиа
            current_data = await state.get_data()
            orders_data = current_data.get('orders_data', {})
            if order_id in orders_data:
                orders_data[order_id]['media_ids'] = [msg.message_id]
                await state.update_data(orders_data=orders_data)
                
            # добавление кнопки к сообщению
            builder = InlineKeyboardBuilder()
            builder.button(text='🔙 К заявке', callback_data=f'admin_order_detail_{order_id}')
                
            await msg.edit_reply_markup(
                reply_markup=builder.as_markup()
            )
                
        else:
            sent_messages = await bot.send_media_group(
                chat_id=callback.message.chat.id,
                media=media_group
            )
                
            # сохранение message_id всех медиа и кнопки
            current_data = await state.get_data()
            orders_data = current_data.get('orders_data', {})
            if order_id in orders_data:
                media_ids = [m.message_id for m in sent_messages]    
                
                # отправка кнопки отдельным сообщением
                builder = InlineKeyboardBuilder()
                builder.button(text='🔙 К заявке', callback_data=f'admin_order_detail_{order_id}')
                    
                msg = await callback.message.answer(
                    text=AdminMessages.ORDERS['back'],
                    parse_mode='HTML', 
                    reply_markup=builder.as_markup()
                )
                media_ids.append(msg.message_id)
                
                orders_data[order_id]['media_ids'] = media_ids
                await state.update_data(orders_data=orders_data)
            
    except Exception as e:
        await callback.message.answer(INVALID_MEDIA.format(e=e))
    
# возврат к деталям заявки
@router.callback_query(F.data.startswith('admin_order_detail_'))
async def back_to_order_detail(callback: CallbackQuery, bot: Bot, state: FSMContext):
    data = await state.get_data()
    order_id = int(callback.data.split('_')[-1])
    orders_data = data.get('orders_data', {})
    
    order_data = orders_data.get(order_id)
    
    # удаление текущего сообщения (медиа с кнопкой "назад")
    await bot.delete_message(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id
    )
        
    # удаление медиа-группы 
    for msg_id in order_data.get('media_ids', []):
        try:
            await bot.delete_message(
            chat_id=callback.message.chat.id,
            message_id=msg_id
            )
        except:
            continue
    
    # восстановление заявки
    await bot.send_message(
        chat_id=callback.message.chat.id,
        text=order_data['original_text'],
        parse_mode='HTML',
        reply_markup=order_data['original_markup']
    )
    
    # очистка данных по этой заявке
    orders_data.pop(order_id, None)
    await state.update_data(orders_data=orders_data)
    
    await callback.answer()
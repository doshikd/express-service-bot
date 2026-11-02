# handlers/client/common.py

from aiogram import Router, Bot
from aiogram.filters import Command
from aiogram.types import Message, InputMediaPhoto, InputMediaVideo, CallbackQuery
from aiogram.fsm.context import FSMContext 
from aiogram.utils.keyboard import InlineKeyboardBuilder
from texts import ClientMessages, INVALID_MEDIA
from keyboards.client.common import reply_keyboard
from database import db 

router = Router()

@router.message(Command('help'))
async def send_help(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        text=ClientMessages.HELP, 
        parse_mode='HTML',
        reply_markup=reply_keyboard
    )

def create_order_keyboard(order: dict):
    # создание клавиатуры для заявки клиента
    builder = InlineKeyboardBuilder()
    
    if order.get('media_ids') and len(order['media_ids']) > 0:
        builder.button(text='🖼 Просмотреть вложения', callback_data=f'client_view_media_{order["id"]}')
    
    return builder

async def send_order_with_media_option(message: Message, order: dict, original_text: str):
    # отправка заявки с кнопкой просмотра вложений
    keyboard = create_order_keyboard(order)
    
    await message.answer(
        text=original_text,
        parse_mode='HTML',
        reply_markup=keyboard.as_markup()
    )

async def handle_media_view(callback: CallbackQuery, bot: Bot, state: FSMContext):
    # обработка просмотра медиа вложений 
    order_id = int(callback.data.split('_')[-1])
    order = await db.get_order_by_id(order_id)
    
    # сохранение оригинального сообщения
    current_data = await state.get_data()
    orders_data = current_data.get('orders_data', {})
    
    parse_mode = 'HTML' if callback.message.entities else None
    original_text = callback.message.html_text if parse_mode == 'HTML' else callback.message.text
    
    orders_data[order_id] = {
        'original_text': original_text,
        'original_markup': callback.message.reply_markup,
        'message_id': callback.message.message_id,
        'parse_mode': parse_mode
    }
    
    await state.update_data(orders_data=orders_data)
    await bot.delete_message(
        chat_id=callback.message.chat.id,
        message_id=callback.message.message_id
    )

    # подготовка медиа
    media_group = []
    for idx, media_id in enumerate(order.get('media_ids', [])):
        if media_id.startswith('AgAC'):  # фото
            media = InputMediaPhoto(
                media=media_id,
                caption=ClientMessages.MEDIA_CAPTION.format(order_number=order['order_number']) if idx == 0 else None,
                parse_mode='HTML'
            )
        else:  # видео
            media = InputMediaVideo(
                media=media_id,
                caption=ClientMessages.MEDIA_CAPTION.format(order_number=order['order_number']) if idx == 0 else None,
                parse_mode='HTML'
            )
        media_group.append(media)
    
    try:
        sent_messages = []
        if len(media_group) == 1:
            builder = InlineKeyboardBuilder()
            builder.button(text='🔙 К заявке', callback_data=f'client_back_to_order_{order_id}')
            
            if isinstance(media_group[0], InputMediaPhoto):
                msg = await bot.send_photo(
                    chat_id=callback.message.chat.id,
                    photo=media_group[0].media,
                    caption=media_group[0].caption,
                    parse_mode='HTML',
                    reply_markup=builder.as_markup()
                )
            else:
                msg = await bot.send_video(
                    chat_id=callback.message.chat.id,
                    video=media_group[0].media,
                    caption=media_group[0].caption,
                    parse_mode='HTML',
                    reply_markup=builder.as_markup()
                )
            sent_messages.append(msg.message_id)
        else:
            messages = await bot.send_media_group(
                chat_id=callback.message.chat.id,
                media=media_group
            )
            sent_messages.extend([m.message_id for m in messages])
            
            builder = InlineKeyboardBuilder()
            builder.button(text='🔙 К заявке', callback_data=f'client_back_to_order_{order_id}')
            
            msg = await callback.message.answer(
                text=ClientMessages.BACK_TO_ORDER,
                reply_markup=builder.as_markup(),
                parse_mode='HTML'
            )
            sent_messages.append(msg.message_id)
        
        current_data = await state.get_data()
        orders_data = current_data.get('orders_data', {})
        if order_id in orders_data:
            orders_data[order_id]['media_ids'] = sent_messages
            await state.update_data(orders_data=orders_data)
        
        await callback.answer()
    
    except Exception as e:
        await callback.message.answer(
            text=INVALID_MEDIA.format(e=e),
            parse_mode='HTML'
        )


async def handle_back_to_order(callback: CallbackQuery, bot: Bot, state: FSMContext):
    # возврат к заявке 
    order_id = int(callback.data.split('_')[-1])
    data = await state.get_data()
    orders_data = data.get('orders_data', {})
    order_data = orders_data.get(order_id)
    
    if not order_data:
        await callback.answer(ClientMessages.ORDER_NOT_FOUND)
        return
    
    # удаление всех медиа-сообщения (игнор ошибок)
    for msg_id in order_data.get('media_ids', []):
        try:
            await bot.delete_message(
                chat_id=callback.message.chat.id,
                message_id=msg_id
            )
        except:
            continue
    
    # удаление сообщения с кнопкой "назад" (если есть)
    try:
        await bot.delete_message(
            chat_id=callback.message.chat.id,
            message_id=callback.message.message_id
        )
    except:
        pass
    
    order = await db.get_order_by_id(order_id)
    
    # восстановление оригинального сообщения с сохранением форматирования
    await bot.send_message(
        chat_id=callback.message.chat.id,
        text=order_data['original_text'], 
        parse_mode=order_data.get('parse_mode', 'HTML'),
        reply_markup=create_order_keyboard(order).as_markup()
    )
    
    # очистка данных
    orders_data.pop(order_id, None)
    await state.update_data(orders_data=orders_data)
    await callback.answer()
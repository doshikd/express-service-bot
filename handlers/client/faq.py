# handlers/client/faq.py

from aiogram import Router, F, Bot
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, InputMediaPhoto, InputMediaVideo, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from texts import ClientMessages, BACK, INVALID_MEDIA
from keyboards.client.faq import faq_keyboard
from keyboards.client.common import reply_keyboard as client_reply_keyboard
from keyboards.admin.common import reply_keyboard as admin_reply_keyboard
from states.client.faq import FAQStates
from utils.album_buffer import add_to_album_buffer
from database import db
from states.admin.faq_reply import FAQReplyState

router = Router()

async def send_question_to_admins(bot: Bot, user_id: int, username: str, question_id: int):
    # отправка вопроса администраторам с кнопками (без медиа)
    question = await db.get_question_by_id(question_id)
    if not question:
        return
        
    admins = await db.get_admins()
    if not admins:
        return 
    
    user_info = (
        ClientMessages.FAQ['user_info'].format(username=username) if username 
        else ClientMessages.FAQ['user_info_fallback'].format(user_id=user_id)
    )
    
    text = (
        f"{ClientMessages.FAQ['admin_question_header']}\n\n"
        f"{user_info}\n\n"
        f"{question['question_text']}"
    )
    
    '''
    # Добавляем информацию о медиа, если они есть
    if question['media_ids']:
        text += f"\n\n📎 Прикреплено {len(question['media_ids'])} медиа-файлов"
    '''
    
    # создание клавиатуры
    builder = InlineKeyboardBuilder()
    builder.button(text="✉️ Ответить", callback_data=f"answer_question_{question_id}")
    
    if question['media_ids']:
        builder.button(text="🖼 Просмотреть медиа", callback_data=f"view_question_media_{question_id}")
    
    for admin in admins:
        try:
            await bot.send_message(
                chat_id=admin['admin_id'],
                text=text,
                parse_mode='HTML',
                reply_markup=builder.as_markup()
            )
        except Exception:
            pass

@router.message(F.text == '❓ FAQ')
async def faq_start(message: Message, state: FSMContext):
    await state.set_state(FAQStates.IN_FAQ_MENU)
    await message.answer(
        text=ClientMessages.FAQ['faq_choice_start'] + ClientMessages.FAQ['faq_choice'],
        reply_markup=faq_keyboard,
        parse_mode='HTML'
    )

@router.message(F.text == '🔧 Что ремонтируете?')
async def what_repair(message: Message):
    await message.answer(
        text=ClientMessages.FAQ['what_repair'],
        parse_mode='HTML',
        reply_markup=faq_keyboard
    )

@router.message(F.text == '💵 Сколько стоит диагностика?')
async def diagnostic_cost(message: Message):
    await message.answer(
        text=ClientMessages.FAQ['diagnostic_cost'],
        parse_mode='HTML',
        reply_markup=faq_keyboard
    )

@router.message(F.text == '⏳ Какие сроки ремонта?')
async def repair_time(message: Message):
    await message.answer(
        text=ClientMessages.FAQ['repair_time'],
        parse_mode='HTML',
        reply_markup=faq_keyboard
    )

@router.message(F.text == '✍️ Свой вопрос')
async def ask_question(message: Message, state: FSMContext):
    await state.set_state(FAQStates.ASK_QUESTION)
    await message.answer(
        text=ClientMessages.FAQ['ask_admin'],
        parse_mode='HTML', 
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text='❌ Отменить', style='danger')]],
            resize_keyboard=True
        )
    )

@router.message(FAQStates.ASK_QUESTION, F.media_group_id)
async def handle_question_album(message: Message, state: FSMContext, bot: Bot):
    album = await add_to_album_buffer(message.media_group_id, message)
    
    if not album or len(album) < 2:
        return

    media_ids = []
    text = ''
    
    for msg in album:
        if msg.photo:
            media_ids.append(msg.photo[-1].file_id)
        elif msg.video:
            media_ids.append(msg.video.file_id)
        if msg.caption:
            text = msg.caption

    if not text:
        await message.answer(
            text=ClientMessages.FAQ['invalid_ask_question_media'],
            parse_mode='HTML', 
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[[KeyboardButton(text='❌ Отменить', style='danger')]],
                resize_keyboard=True
            )
        )
        return

    # сохранение вопроса в БД
    question_id = await db.save_client_question(message.from_user.id, text, media_ids)
    
    await state.clear()
    await send_question_to_admins(bot, message.from_user.id, message.from_user.username, question_id)
    await message.answer(
        text=ClientMessages.FAQ['question_sent'],
        parse_mode='HTML', 
        reply_markup=client_reply_keyboard
    )

@router.message(FAQStates.ASK_QUESTION, (F.photo | F.video) & ~F.media_group_id)
async def handle_single_media(message: Message, state: FSMContext, bot: Bot):
    text = message.caption or ''
    if not text:
        await message.answer(
            text=ClientMessages.FAQ['invalid_ask_question_media'],
            parse_mode='HTML', 
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[[KeyboardButton(text='❌ Отменить', style='danger')]],
                resize_keyboard=True
            )
        )
        return

    media_id = message.photo[-1].file_id if message.photo else message.video.file_id

    # сохранение вопроса в БД
    question_id = await db.save_client_question(message.from_user.id, text, [media_id])
    
    await state.clear()
    await send_question_to_admins(bot, message.from_user.id, message.from_user.username, question_id)
    await message.answer(
        text=ClientMessages.FAQ['question_sent'],
        parse_mode='HTML', 
        reply_markup=client_reply_keyboard
    )

@router.message(FAQStates.ASK_QUESTION, F.text)
async def handle_text_question(message: Message, state: FSMContext, bot: Bot):
    if message.text == '❌ Отменить':
        await state.clear()
        await message.answer(
            text=ClientMessages.FAQ['question_canceled'],
            parse_mode='HTML', 
            reply_markup=client_reply_keyboard
        )
        return

    # сохранение вопроса в БД
    question_id = await db.save_client_question(message.from_user.id, message.text, None)
    
    await state.clear()
    await send_question_to_admins(bot, message.from_user.id, message.from_user.username, question_id)
    await message.answer(
        text=ClientMessages.FAQ['question_sent'],
        parse_mode='HTML', 
        reply_markup=client_reply_keyboard
    )

@router.message(F.text == '↩️ Назад')
async def faq_back(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        text=BACK,
        parse_mode='HTML', 
        reply_markup=client_reply_keyboard
    )
    
@router.message(FAQStates.IN_FAQ_MENU, F.text)
async def handle_faq_menu_text(message: Message):
    await message.answer(
        text=ClientMessages.FAQ['invalid_input'] + ClientMessages.FAQ['faq_choice'],
        parse_mode='HTML',
        reply_markup=faq_keyboard
    )

@router.callback_query(F.data.startswith('answer_question_'))
async def answer_question_handler(callback: CallbackQuery, state: FSMContext, bot: Bot):
    # обработчик кнопки ответа на вопрос
    question_id = int(callback.data.split('_')[-1])
    question = await db.get_question_by_id(question_id)
    
    if not question:
        await callback.answer(ClientMessages.FAQ['question_not_found'])
        return
    
    # сохранение оригинального сообщения с его форматированием
    original_text = callback.message.html_text if callback.message.entities else callback.message.text
    parse_mode = 'HTML' if callback.message.entities else None
    
    # редактирование сообщения, с убиранием кнопки (сохраняя форматирование)
    try:
        await bot.edit_message_text(
            chat_id=callback.message.chat.id,
            message_id=callback.message.message_id,
            text=original_text,
            parse_mode=parse_mode,
            reply_markup=None
        )
    except Exception:
        pass
    
    # сохранение данных вопроса с информацией о форматировании
    await state.set_state(FAQReplyState.WAITING_FOR_REPLY)
    await state.update_data(
        question_id=question_id,
        user_id=question['user_id'],
        original_message_id=callback.message.message_id,
        original_text=original_text,
        original_parse_mode=parse_mode,
        has_media=bool(question['media_ids']),
        no_buttons_message_id=callback.message.message_id
    )
    
    # отправка сообщения с инструкцией
    instruction_msg = await callback.message.answer(
        text=ClientMessages.FAQ['answer_client'],
        parse_mode='HTML', 
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text="❌ Отменить ответ", style='danger')]],
            resize_keyboard=True
        )
    )
    
    await state.update_data(instruction_message_id=instruction_msg.message_id)
    await callback.answer()

@router.message(FAQReplyState.WAITING_FOR_REPLY, F.text == "❌ Отменить ответ")
async def cancel_reply(message: Message, state: FSMContext, bot: Bot):
    # отмена ответа на вопрос
    data = await state.get_data()
    
    # удаление сообщения с инструкцией
    try:
        await bot.delete_message(
            chat_id=message.chat.id,
            message_id=data['instruction_message_id']
        )
    except:
        pass
    
    # удаление сообщения без кнопок
    try:
        await bot.delete_message(
            chat_id=message.chat.id,
            message_id=data['no_buttons_message_id']
        )
    except:
        pass
    
    # восстановление оригинального сообщения с кнопками и форматированием
    question_id = data['question_id']
    question = await db.get_question_by_id(question_id)
    
    builder = InlineKeyboardBuilder()
    builder.button(text="✉️ Ответить", callback_data=f"answer_question_{question_id}")
    
    if question and question['media_ids']:
        builder.button(text="🖼 Просмотреть медиа", callback_data=f"view_question_media_{question_id}")
    
    await bot.send_message(
        chat_id=message.chat.id,
        text=data['original_text'],
        parse_mode=data.get('original_parse_mode', 'HTML'),
        reply_markup=builder.as_markup()
    )
    
    await message.answer(
        text=ClientMessages.FAQ['answer_canceled'],
        parse_mode='HTML', 
        reply_markup=admin_reply_keyboard
    )
    
    await state.clear()

@router.message(FAQReplyState.WAITING_FOR_REPLY, F.media_group_id)
async def handle_reply_album(message: Message, state: FSMContext, bot: Bot):
    # обработка альбома медиа в ответе
    album = await add_to_album_buffer(message.media_group_id, message)
    if not album:
        return
        
    data = await state.get_data()
    user_id = data['user_id']
    
    media_group = []
    media_ids = []
    
    for idx, msg in enumerate(album):
        if msg.photo:
            media = InputMediaPhoto(
                media=msg.photo[-1].file_id,
                caption=ClientMessages.FAQ['admin_answer'].format(message=message.caption or "Ответ от администратора") if idx == 0 else None,
                parse_mode='HTML'
            )
            media_ids.append(msg.photo[-1].file_id)
        elif msg.video:
            media = InputMediaVideo(
                media=msg.video.file_id,
                caption=ClientMessages.FAQ['admin_answer'].format(message=message.caption or "Ответ от администратора") if idx == 0 else None,
                parse_mode='HTML'
            )
            media_ids.append(msg.video.file_id)
        else:
            continue
        media_group.append(media)
    
    try:
        if len(media_group) == 1:
            if isinstance(media_group[0], InputMediaPhoto):
                await bot.send_photo(
                    chat_id=user_id,
                    photo=media_group[0].media,
                    caption=media_group[0].caption,
                    parse_mode='HTML'
                )
            else:
                await bot.send_video(
                    chat_id=user_id,
                    video=media_group[0].media,
                    caption=media_group[0].caption,
                    parse_mode='HTML'
                )
        else:
            await bot.send_media_group(
                chat_id=user_id,
                media=media_group
            )
        
        # удаление сообщения с инструкцией
        try:
            await bot.delete_message(
                chat_id=message.chat.id,
                message_id=data['instruction_message_id']
            )
        except:
            pass
        
        '''
        # Удаляем оригинальное сообщение с вопросом
        try:
            await bot.delete_message(
                chat_id=message.chat.id,
                message_id=data['original_message_id']
            )
        except:
            pass
        '''
        
        await message.answer(
            text=ClientMessages.FAQ['answer_sent'],
            parse_mode='HTML', 
            reply_markup=admin_reply_keyboard
        )
    except Exception as e:
        await message.answer(
            text=ClientMessages.FAQ['invalid_answer'].format(e=e),
            parse_mode='HTML', 
            reply_markup=admin_reply_keyboard
        )
    
    await state.clear()

@router.message(FAQReplyState.WAITING_FOR_REPLY, (F.photo | F.video) & ~F.media_group_id)
async def handle_reply_single_media(message: Message, state: FSMContext, bot: Bot):
    # обработка одиночного медиа в ответе
    data = await state.get_data()
    user_id = data['user_id']
    
    try:
        if message.photo:
            await bot.send_photo(
                chat_id=user_id,
                photo=message.photo[-1].file_id,
                caption=ClientMessages.FAQ['admin_answer'].format(message=message.caption or "Ответ от администратора"),
                parse_mode='HTML'
            )
        elif message.video:
            await bot.send_video(
                chat_id=user_id,
                video=message.video.file_id,
                caption=ClientMessages.FAQ['admin_answer'].format(message=message.caption or "Ответ от администратора"),
                parse_mode='HTML'
            )
            
        # удаление сообщения с инструкцией
        try:
            await bot.delete_message(
                chat_id=message.chat.id,
                message_id=data['instruction_message_id']
            )
        except:
            pass
        
        '''
        # Удаляем оригинальное сообщение с вопросом
        try:
            await bot.delete_message(
                chat_id=message.chat.id,
                message_id=data['original_message_id']
            )
        except:
            pass
        '''
        
        await message.answer(
            text=ClientMessages.FAQ['answer_sent'],
            parse_mode='HTML', 
            reply_markup=admin_reply_keyboard
        )
    except Exception as e:
        await message.answer(
            text=ClientMessages.FAQ['invalid_answer'].format(e=e),
            parse_mode='HTML', 
            reply_markup=admin_reply_keyboard
        )
    
    await state.clear()

@router.message(FAQReplyState.WAITING_FOR_REPLY, F.text)
async def handle_reply_text(message: Message, state: FSMContext, bot: Bot):
    # обработка текстового ответа
    data = await state.get_data()
    user_id = data['user_id']
    
    try:
        await bot.send_message(
            chat_id=user_id,
            text=ClientMessages.FAQ['admin_answer'].format(message=message.text),
            parse_mode='HTML'
        )
        
        # удаление сообщения с инструкцией
        try:
            await bot.delete_message(
                chat_id=message.chat.id,
                message_id=data['instruction_message_id']
            )
        except:
            pass
        
        '''
        # Удаляем оригинальное сообщение с вопросом
        try:
            await bot.delete_message(
                chat_id=message.chat.id,
                message_id=data['original_message_id']
            )
        except:
            pass
        '''
        
        await message.answer(
            text=ClientMessages.FAQ['answer_sent'],
            parse_mode='HTML', 
            reply_markup=admin_reply_keyboard
        )
    except Exception as e:
        await message.answer(
            text=ClientMessages.FAQ['invalid_answer'].format(e=e),
            parse_mode='HTML', 
            reply_markup=admin_reply_keyboard
        )
    
    await state.clear()
    
@router.callback_query(F.data.startswith('view_question_media_'))
async def view_question_media(callback: CallbackQuery, bot: Bot, state: FSMContext):
    question_id = int(callback.data.split('_')[-1])
    question = await db.get_question_by_id(question_id)
    
    if not question or not question['media_ids']:
        await callback.answer(ClientMessages.FAQ['no_media'])
        return
    
    # получение текущих данных состояния
    current_data = await state.get_data()
    questions_data = current_data.get('questions_data', {})
    
    # сохранение оригинального сообщения с его форматированием
    questions_data[question_id] = {
        'original_message_id': callback.message.message_id,
        'original_text': callback.message.html_text if callback.message.entities else callback.message.text,
        'original_parse_mode': 'HTML' if callback.message.entities else None,
        'original_markup': callback.message.reply_markup,
        'media_message_ids': [],
        'button_message_id': None
    }
    
    await state.update_data(questions_data=questions_data)
    
    # удаление оригинального сообщения
    try:
        await bot.delete_message(
            chat_id=callback.message.chat.id,
            message_id=callback.message.message_id
        )
    except:
        pass
    
    # отправка медиа
    media_group = []
    for media_id in question['media_ids']:
        if media_id.startswith('AgAC'):  # фото
            media_group.append(InputMediaPhoto(
                media=media_id,
                caption=ClientMessages.FAQ['media_caption'] if len(media_group) == 0 else None
            ))
        else:  # видео
            media_group.append(InputMediaVideo(
                media=media_id,
                caption=ClientMessages.FAQ['media_caption'] if len(media_group) == 0 else None
            ))
    
    try:
        if len(media_group) == 1:
            # для одиночного медиа - прикрепление кнопки прямо к нему
            builder = InlineKeyboardBuilder()
            builder.button(text='🔙 К вопросу', callback_data=f'back_to_question_{question_id}')
            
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
            
            # обновление данных состояния
            questions_data[question_id]['media_message_ids'] = [msg.message_id]
            
        else:
            # для группы медиа - сначала отправка медиа, потом кнопки отдельным сообщением
            messages = await bot.send_media_group(
                chat_id=callback.message.chat.id,
                media=media_group,
            )
            
            builder = InlineKeyboardBuilder()
            builder.button(text='🔙 К вопросу', callback_data=f'back_to_question_{question_id}')
            
            msg = await callback.message.answer(
                text=ClientMessages.FAQ['back'],
                parse_mode='HTML', 
                reply_markup=builder.as_markup()
            )
            
            # обновление данных состояния
            questions_data[question_id]['media_message_ids'] = [m.message_id for m in messages]
            questions_data[question_id]['button_message_id'] = msg.message_id
            
        await state.update_data(questions_data=questions_data)
            
    except Exception as e:
        await callback.message.answer(text=INVALID_MEDIA.format(e=e))
    
    await callback.answer()
    
@router.callback_query(F.data.startswith('back_to_question_'))
async def back_to_question(callback: CallbackQuery, bot: Bot, state: FSMContext):
    question_id = int(callback.data.split('_')[-1])
    
    # получение данных состояния
    data = await state.get_data()
    questions_data = data.get('questions_data', {})
    question_data = questions_data.get(question_id)
    
    if not question_data:
        await callback.answer(text=ClientMessages.FAQ['question_not_found'], parse_mode='HTML')
        return
    
    # удаление всех медиа-сообщения для этого вопроса
    for msg_id in question_data.get('media_message_ids', []):
        try:
            await bot.delete_message(
                chat_id=callback.message.chat.id,
                message_id=msg_id
            )
        except:
            pass
    
    # удаление сообщения с кнопкой (если было отдельное)
    if question_data.get('button_message_id'):
        try:
            await bot.delete_message(
                chat_id=callback.message.chat.id,
                message_id=question_data['button_message_id']
            )
        except:
            pass
    
    # восстановление оригинального сообщения с форматированием
    builder = InlineKeyboardBuilder()
    builder.button(text="✉️ Ответить", callback_data=f"answer_question_{question_id}")
    builder.button(text="🖼 Просмотреть медиа", callback_data=f"view_question_media_{question_id}")
    
    await bot.send_message(
        chat_id=callback.message.chat.id,
        text=question_data['original_text'],
        parse_mode=question_data.get('original_parse_mode', 'HTML'),
        reply_markup=builder.as_markup()
    )
    
    # удаление данных этого вопроса из состояния
    questions_data.pop(question_id, None)
    await state.update_data(questions_data=questions_data)
    
    await callback.answer()
from aiogram import Router, F, Bot
from aiogram.types import Message, ReplyKeyboardRemove
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command
from database import db
from texts import AdminMessages, ClientMessages
from states.admin.management import AddAdminState, RemoveAdminState
from keyboards.admin.common import reply_keyboard as admin_reply_keyboard
from keyboards.client.common import reply_keyboard as client_reply_keyboard
from commands import set_commands

router = Router()

async def notify_user_about_admin_status(bot: Bot, tg_id: int, is_admin: bool):
    try:
        # проверка, есть ли пользователь в базе
        user_exists = await db.user_exists(tg_id)
        if not user_exists:
            return  # нет уведомления, если пользователь никогда не запускал бот
        
        if is_admin:
            await bot.send_message(
                chat_id=tg_id,
                text=AdminMessages.MANAGEMENT['new_admin_notification'],
                parse_mode='HTML',
                reply_markup=admin_reply_keyboard
            )
        else:
            await bot.send_message(
                chat_id=tg_id,
                text=AdminMessages.MANAGEMENT['removed_admin_notification'],
                parse_mode='HTML',
                reply_markup=client_reply_keyboard
            )
        # обновление команд для пользователя
        await set_commands(bot)
    except Exception:
        return

@router.message(Command('add_admin'))
async def add_admin_command(message: Message, state: FSMContext):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    await state.set_state(AddAdminState.waiting_for_admin_id)
    await message.answer(
        text=AdminMessages.MANAGEMENT['new_admin_id'],
        parse_mode='HTML',
        reply_markup=ReplyKeyboardRemove()
    )

@router.message(Command('remove_admin'))
async def remove_admin_command(message: Message, state: FSMContext):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    await state.set_state(RemoveAdminState.waiting_for_admin_id)
    await message.answer(
        text=AdminMessages.MANAGEMENT['del_admin_id'],
        parse_mode='HTML',
        reply_markup=ReplyKeyboardRemove()
    )

@router.message(F.text == '👥 Текущие админы')
async def show_current_admins(message: Message):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    admins = await db.get_admins()
    if not admins:
        await message.answer(text=AdminMessages.MANAGEMENT['no_admins'], parse_mode='HTML')
        return
        
    response = AdminMessages.MANAGEMENT['admins_list_header']
    for admin in admins:
        username = admin['username'] or 'не указан'
        response += AdminMessages.MANAGEMENT['admin_info'].format(
            admin_id=admin['admin_id'],
            username=username
        )
    
    await message.answer(text=response, parse_mode='HTML', reply_markup=admin_reply_keyboard)

@router.message(AddAdminState.waiting_for_admin_id, F.text)
async def process_add_admin(message: Message, state: FSMContext, bot: Bot):
    try:
        admin_id = int(message.text.strip())
        
        # проверка, не является ли пользователь уже админом
        if await db.is_admin(admin_id):
            await message.answer(
                text=AdminMessages.MANAGEMENT['admin_exists'].format(admin_id=admin_id),
                parse_mode='HTML', 
                reply_markup=admin_reply_keyboard
            )
            await state.clear()
            return
        
        # добавление нового админа
        try:
            user = await bot.get_chat(admin_id)
            username = user.username
        except:
            username = None
            
        await db.add_admin(admin_id, username)
        username_part = username if username else "без username"
        
        # уведомление нового админа
        await notify_user_about_admin_status(bot, admin_id, True)
        
        await message.answer(
            text=AdminMessages.MANAGEMENT['admin_added'].format(admin_id=admin_id, username=username_part),
            parse_mode='HTML',
            reply_markup=admin_reply_keyboard
        )
        
        await state.clear()
    except ValueError:
        await message.answer(
            text=AdminMessages.MANAGEMENT['invalid_id'],
            parse_mode='HTML', 
            reply_markup=admin_reply_keyboard
        )
        await state.clear()

@router.message(RemoveAdminState.waiting_for_admin_id, F.text)
async def process_remove_admin(message: Message, state: FSMContext, bot: Bot):
    try:
        admin_id = int(message.text.strip())
        current_admin_id = message.from_user.id
        
        # защита от самовыпиливания
        if admin_id == current_admin_id:
            await message.answer(
                AdminMessages.MANAGEMENT['cannot_del_yourself'],
                parse_mode='HTML', 
                reply_markup=admin_reply_keyboard
            )
            await state.clear()
            return
        
        # проверка, существует ли такой администратор
        if not await db.is_admin(admin_id):
            await message.answer(
                text=AdminMessages.MANAGEMENT['admin_not_found'].format(admin_id=admin_id),
                parse_mode='HTML',
                reply_markup=admin_reply_keyboard
            )
            await state.clear()
            return
            
        # получение информации об админе для отображения
        admin_info = await db.get_admin_info(admin_id)
        username_part = f"{admin_info['username']}" if admin_info['username'] else "без username"
        
        # удаление админа
        await db.remove_admin(admin_id)
        
        # уведомление бывшего админа
        await notify_user_about_admin_status(bot, admin_id, False)
        
        await message.answer(
            text=AdminMessages.MANAGEMENT['admin_removed'].format(admin_id=admin_id, username=username_part),
            parse_mode='HTML',
            reply_markup=admin_reply_keyboard
        )
        
        await state.clear()
    except ValueError:
        await message.answer(
            text=AdminMessages.MANAGEMENT['invalid_id'],
            parse_mode='HTML', 
            reply_markup=admin_reply_keyboard
        )
        await state.clear()

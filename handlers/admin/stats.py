# handlers/admin/stats.py

from aiogram import Router, F 
from aiogram.types import Message 
from aiogram.fsm.context import FSMContext
from database import db 
from texts import AdminMessages, ClientMessages, BACK
from keyboards.admin.common import reply_keyboard
from keyboards.admin.stats import stats_keyboard
from states.admin.stats import StatsStates
# from config import ADMIN_IDS

router = Router()

@router.message(F.text == '📊 Статистика')
async def stats_menu(message: Message, state: FSMContext):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    await state.set_state(StatsStates.VIEWING_STATS)
    
    await message.answer(
        text=AdminMessages.STATS['menu'],
        parse_mode='HTML',
        reply_markup=stats_keyboard
    )
        
@router.message(StatsStates.VIEWING_STATS, F.text == '📅 За день')
async def daily_stats(message: Message):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    await show_stats(message, 'day', 'день')
        
@router.message(StatsStates.VIEWING_STATS, F.text == '📆 За неделю')
async def weekly_stats(message: Message):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    await show_stats(message, 'week', 'неделю')
        
@router.message(StatsStates.VIEWING_STATS, F.text == '🗓 За месяц')
async def monthly_stats(message: Message):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    await show_stats(message, 'month', 'месяц')
        
async def show_stats(message: Message, period: str, period_name: str):
    stats = await db.get_stats(period)
    
    if not stats or stats['count'] == 0:
        await message.answer(
            text=AdminMessages.STATS['no_data'],
            parse_mode='HTML', 
            reply_markup=stats_keyboard
        )
        return 
    
    # форматирование среднего времени ремонта
    avg_time = round(stats['avg_days'], 1) if stats['avg_days'] else 'нет данных'
    
    # форматирование средней оценки
    avg_rating = round(stats['avg_rating'], 1) if stats['avg_rating'] else 'нет дынных'
    
    text = (
        AdminMessages.STATS['stats_header'].format(period=period_name) +
        AdminMessages.STATS['orders_count'].format(count=stats['count']) + '\n' +
        AdminMessages.STATS['avg_repair_time'].format(avg_time=avg_time) + '\n' +
        AdminMessages.STATS['avg_rating'].format(avg_rating=avg_rating)
    ) # многострочное выражение в скобках для лучшей читаемости
    
    await message.answer(
        text=text,
        parse_mode='HTML',
        reply_markup=stats_keyboard
    )
    
@router.message(StatsStates.VIEWING_STATS, F.text == '🔙 Назад')
async def back_to_main_menu(message: Message, state: FSMContext):
    if not await db.is_admin(message.from_user.id):
        return await message.answer(text=ClientMessages.ACCESS_FORBIDDEN, parse_mode='HTML')
    
    await state.clear()
    
    await message.answer(
        text=BACK,
        parse_mode='HTML', 
        reply_markup=reply_keyboard
    )
    
@router.message(StatsStates.VIEWING_STATS, F.text)
async def handle_invalid_filter_input(message: Message):
    await message.answer(
        text=AdminMessages.INVALID_STATS_CHOICE,
        parse_mode='HTML', 
        reply_markup=stats_keyboard
    )
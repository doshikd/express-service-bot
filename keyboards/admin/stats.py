# keyboards/admin/stats.py

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

stats_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='📅 За день'), KeyboardButton(text='📆 За неделю')],
        [KeyboardButton(text='🗓 За месяц'), KeyboardButton(text='🔙 Назад')],
    ],
    resize_keyboard=True
)
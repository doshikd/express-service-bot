# keyboards/admin/orders_filter.py

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

orders_filter_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='🆕 Новые'), KeyboardButton(text='🛠 В работе')],
        [KeyboardButton(text='✅ Завершённые'), KeyboardButton(text='❌ Отказы')],
        [KeyboardButton(text='🔙 Назад')]
    ],
    resize_keyboard=True
)
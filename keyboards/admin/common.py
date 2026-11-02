# keyboards/admin/common.py

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

reply_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='📋 Просмотр списка заявок'), KeyboardButton(text='🔍 Поиск заявки')],
        [KeyboardButton(text='📊 Статистика'), KeyboardButton(text='👥 Текущие админы')]
    ],
    resize_keyboard=True
)
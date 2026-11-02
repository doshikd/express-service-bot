# keyboards/client/faq.py
# клавиатуры для вопросов

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


faq_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='🔧 Что ремонтируете?'), KeyboardButton(text='💵 Сколько стоит диагностика?')],
        [KeyboardButton(text='⏳ Какие сроки ремонта?'), KeyboardButton(text='✍️ Свой вопрос')],
        [KeyboardButton(text='↩️ Назад')]
    ],
    resize_keyboard=True
)
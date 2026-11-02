# keyboards/client/common.py
# общая клавиатура (главное меню)

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


reply_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='🛠️ Запись на ремонт'), KeyboardButton(text='ℹ️ Информация о сервисе')],
        [KeyboardButton(text='⌛️ История заявок'), KeyboardButton(text='❓ FAQ')],
        [KeyboardButton(text='🔍 Отслеживание статуса ремонта')],
    ],
    resize_keyboard=True
)
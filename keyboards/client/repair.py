# keyboards/client/repair.py
# клавиатуры для записи на ремонт

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

# создание клавиатуры для выбора бренда из списка
def _create_brands_keyboard(brands: list[str], row_width: int = 2):
    buttons = [KeyboardButton(text=brand) for brand in brands]
    keyboard = []
    
    # разбивка кнопок на ряды
    for i in range(0, len(buttons), row_width):
        keyboard.append(buttons[i:i+row_width])
    
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

# типы устройств
DEVICE_TYPES = ['📱 Смартфон', '💻 Ноутбук', '📋 Планшет', '❓ Другое устройство', '↩️ Назад']

# бренды
PHONE_TABLET_BRANDS = ['Apple', 'Samsung', 'Huawei', 'Honor', 'Xiaomi', '❓ Другой бренд']
LAPTOP_BRANDS = ['Apple', 'Huawei', 'Honor', 'Asus', 'MSI', '❓ Другой бренд']

# функция для создания клавиатуры типов устройств
def get_device_keyboard(include_back_button: bool = False):
    keyboard = []
    
    # добавление базовых типов устройств
    keyboard.append([KeyboardButton(text='📱 Смартфон'), KeyboardButton(text='💻 Ноутбук')])
    keyboard.append([KeyboardButton(text='📋 Планшет'), KeyboardButton(text='❓ Другое устройство')])
    
    # добавление кнопки "Назад", если требуется
    if include_back_button:
        keyboard.append([KeyboardButton(text='↩️ Назад')])
    
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)

# клавиатура для создания заявки (с кнопкой "Назад")
device_keyboard = get_device_keyboard(include_back_button=True)

# клавиатура для редактирования (без кнопки "Назад")
edit_device_keyboard = get_device_keyboard(include_back_button=False)

# клавиатуры для выбора бренда 
phone_tablet_brands_keyboard = _create_brands_keyboard(PHONE_TABLET_BRANDS)
laptop_brands_keyboard = _create_brands_keyboard(LAPTOP_BRANDS)

# клавиатура для подтверждения заявки
confirm_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='✅ Подтвердить заявку', style='success')],
        [KeyboardButton(text='✏️ Изменить данные', style='primary')],
        [KeyboardButton(text='❌ Отменить заявку', style='danger')],
    ],
    resize_keyboard=True
)

edit_menu_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='📱 Тип устройства'), KeyboardButton(text='🏷️ Бренд')],
        [KeyboardButton(text='🔢 Модель'), KeyboardButton(text='❗️ Проблема')],
        [KeyboardButton(text='📸 Фото/Видео'), KeyboardButton(text='👤 Контакты')],
        [KeyboardButton(text='↩️ Назад')],
    ],
    resize_keyboard=True
)
import asyncio 
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (Message, 
                           BotCommand, 
                           ReplyKeyboardMarkup, 
                           KeyboardButton,
                           ReplyKeyboardRemove)
from aiogram.fsm.context import FSMContext 
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime

BOT_TOKEN = '7455215546:AAE6LM7MS9lUgRW6PSelWjlO8vLc70icDlw'

bot = Bot(token=BOT_TOKEN)
router = Router()

# состояния для FSM
class RepairOrder(StatesGroup):
    CHOOSE_DEVICE = State()
    ENTER_CUSTOM_DEVICE = State() 
    CHOOSE_BRAND = State() 
    ENTER_CUSTOM_BRAND = State()
    ENTER_MODEL = State()
    DESCRIBE_ISSUE = State()
    ADD_MEDIA = State()
    ENTER_CONTACTS = State()
    CONFIRM_ORDER = State() 

# начальные команды
commands = [
    BotCommand(command='start', description='Начать работу'),
    # BotCommand(command='menu', description='Показать меню'),
    BotCommand(command='help', description='Помощь')
]

# главное меню
reply_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='🛠️ Запись на ремонт'), KeyboardButton(text='👨🏼‍🔧 Информация о сервисе')],
        [KeyboardButton(text='🔍 Отслеживание статуса ремонта'), KeyboardButton(text='❓ FAQ')],
        [KeyboardButton(text='⌛️ История заявок')],
    ],
    resize_keyboard=True
)

# клавиатура для выбора типа устройства
device_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='📱 Смартфон'), KeyboardButton(text='💻 Ноутбук')],
        # [KeyboardButton(text='🖥️ Компьютер')],
        [KeyboardButton(text='📋 Планшет'), KeyboardButton(text='❓ Другое устройство')],
        [KeyboardButton(text='↩️ Назад')],
    ],
    resize_keyboard=True
)

phone_tablet_brands_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='Apple'), KeyboardButton(text='Samsung')],
        [KeyboardButton(text='Huawei'), KeyboardButton(text='Honor')],
        [KeyboardButton(text='Xiaomi'), KeyboardButton(text='❓ Другой бренд')],
    ],
    resize_keyboard=True
)

laptop_brands_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='Apple'), KeyboardButton(text='Huawei')],
        [KeyboardButton(text='Honor'), KeyboardButton(text='Asus')],
        [KeyboardButton(text='MSI'), KeyboardButton(text='❓ Другой бренд')],
    ],
    resize_keyboard=True
)

# клавиатура для подтверждения заявки
confirm_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text='✅ Подтвердить заявку')],
        [KeyboardButton(text='✏️ Изменить данные')],
        [KeyboardButton(text='❌ Отменить заявку')],
    ],
    resize_keyboard=True
)

DEVICE_TYPES = ['📱 Смартфон', '💻 Ноутбук', '📋 Планшет', '❓ Другое устройство', '↩️ Назад']
PHONE_TABLET_BRANDS = ['Apple', 'Samsung', 'Huawei', 'Honor', 'Xiaomi', '❓ Другой бренд']
LAPTOP_BRANDS = ['Apple', 'Huawei', 'Honor', 'Asus', 'MSI', '❓ Другой бренд']

SERVICE_INFO = """
🔧 <b>Добро пожаловать в сервисный центр Express Сервис!</b> 🔧

🏢 <b>Адрес:</b>
<i>г. Москва, ул. Нагорная, д. 30, корпус 1</i>
(5 минут от метро Нагорная)

🕒 <b>Режим работы:</b>
<b>Ежедневно</b> с 10:00 до 20:00

📞 <b>Контактный телефон:</b>
+7 (999) 860-29-80

📍 <b>Мы на карте:</b>
https://yandex.ru/maps/-/CHDU6TlF
"""

def get_greeting():
    hour = datetime.now().hour
    if 6 <= hour < 12:
        return 'Доброе утро'
    elif 12 <= hour < 18:
        return 'Добрый день'
    elif 18 <= hour <= 23:
        return 'Добрый вечер'
    else:
        return 'Доброй ночи'

START_MESSAGE = """
{greeting}, <b>{username}</b>! 👋

Я — <b>бот сервисного центра Express Сервис</b>.

Готов помочь Вам с любыми вопросами по ремонту — быстро и удобно.

Вот что я могу предложить:

🛠️ Записаться на ремонт  
👨🏼‍🔧 Узнать информацию о сервисе  
🔍 Проверить статус ремонта  
❓ Получить ответы на частые вопросы  
⌛️ Просмотреть историю заявок

Выберите нужный пункт в меню ниже 👇
"""


HELP_MESSAGE = """
ℹ️ <b>Это бот сервисного центра <i>Express Сервис</i></b>

Здесь Вы можете:

🔹 <b>Оформить заявку</b> на ремонт Вашей техники  
🔹 <b>Узнать статус</b> текущего ремонта  
🔹 <b>Получить информацию</b> о нашем сервисе  
🔹 <b>Просмотреть</b> ответы на часто задаваемые вопросы  
🔹 <b>Посмотреть историю</b> Ваших обращений  

Просто выберите нужный пункт в меню ниже 👇
"""

DEVICE_CHOICE_TEXT = """
<b>📱 Выберите тип устройства</b>

Укажите, что Вы хотите отремонтировать. Если нужного варианта нет — нажмите «Другое устройство».
"""

BRAND_CHOICE_TEXT = """
<b>🏷️ Укажите бренд устройства</b>

Выберите бренд из списка или нажмите «Другой бренд», чтобы ввести вручную.
"""

CONFIRM_MESSAGE = """
<b>✅ Ваша заявка оформлена!</b>

🆔 <b>Номер:</b> {order_number}  
📅 <b>Дата:</b> {date}

📍 <b>Адрес сервиса:</b> г. Москва, ул. Нагорная, д. 30, к. 1  
🕓 <b>Режим работы:</b> ежедневно с 10:00 до 20:00  
📞 <b>Контактный телефон:</b> +7 (999) 860-29-80

<b>Что делать дальше?</b>
1️⃣ Подходите в сервис в удобное время  
2️⃣ Назовите номер заявки  
3️⃣ Получите диагностику и расчёт стоимости

Спасибо, что выбрали нас! 😊
"""

'''
inline_kb = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text='Запись на ремонт', callback_data='make_appointment')],
    [InlineKeyboardButton(text='Информация о сервисе', callback_data='info')],
    [InlineKeyboardButton(text='Отслеживание статуса ремонта', callback_data='tracking_repair_status')],
    [InlineKeyboardButton(text='FAQ', callback_data='faq')],
    [InlineKeyboardButton(text='История заявок', callback_data='application_history')],
])


@router.message(Command('menu'))
async def show_menu(message: Message):
    await message.answer('Выбери вариант:', reply_markup=inline_kb)

    
@router.callback_query(lambda callback: callback.data in ['make_appointment', 'info', 'tracking_repair_status', 'faq', 'application_history'])
async def process_callback(callback: CallbackQuery):
    if callback.data == 'make_appointment':
        await callback.message.answer('Вы нажали Запись на ремонт')
    elif callback.data == 'info':
        await callback.message.answer('Вы нажали Информация о сервисе')
    elif callback.data == 'tracking_repair_status':
        await callback.message.answer('Вы нажали Отслеживание статуса ремонта')
    elif callback.data == 'faq':
        await callback.message.answer('Вы нажали FAQ')
    elif callback.data == 'application_history':
        await callback.message.answer('Вы нажали История заявок')
    else:
        await callback.answer()
'''

@router.message(CommandStart())
async def start_handler(message: Message, bot: Bot):
    await bot.set_my_commands(commands)
    greeting = get_greeting()
    username = message.from_user.first_name or message.from_user.username or 'пользователь'
    
    await message.answer( 
        text=START_MESSAGE.format(greeting=greeting, username=username),
        parse_mode='HTML', 
        reply_markup=reply_keyboard
    )

@router.message(Command('help'))
async def send_welcome(message: Message):
    await message.answer(
        text=HELP_MESSAGE, 
        parse_mode='HTML'
    )
    
@router.message(F.text == '🛠️ Запись на ремонт')
async def start_repair_order(message: Message, state: FSMContext):
    await state.set_state(RepairOrder.CHOOSE_DEVICE)
    await message.answer(
        text="🔧 <b>Давайте оформим заявку на ремонт</b>\n\n" + DEVICE_CHOICE_TEXT,
        parse_mode='HTML',
        reply_markup=device_keyboard
    )
    
@router.message(RepairOrder.CHOOSE_DEVICE)
async def process_device_type(message: Message, state: FSMContext):
    if message.text not in DEVICE_TYPES:
        await message.answer(
            text="⚠️ <b>Пожалуйста, выберите тип устройства из предложенных вариантов</b>\n\n" + DEVICE_CHOICE_TEXT,
            parse_mode='HTML',
            reply_markup=device_keyboard
        )
        return
    
    if message.text == '↩️ Назад':
        await state.clear()
        await message.answer(text='Возвращаюсь в главное меню...', reply_markup=reply_keyboard)
        return 
    
    elif message.text == '❓ Другое устройство':
        await state.set_state(RepairOrder.ENTER_CUSTOM_DEVICE)
        await message.answer(
            text='Пожалуйста, введите тип вашего устройства:',
            reply_markup=ReplyKeyboardRemove()
        )
    else:
        device_type = message.text[2:]
        await state.update_data(device_type=device_type)
        await state.set_state(RepairOrder.CHOOSE_BRAND)
        
        if message.text == '📱 Смартфон' or message.text == '📋 Планшет':
            await message.answer(
                text=BRAND_CHOICE_TEXT,
                parse_mode='HTML',
                reply_markup=phone_tablet_brands_keyboard
            )
        elif message.text == '💻 Ноутбук':
            await message.answer(
                text=BRAND_CHOICE_TEXT,
                parse_mode='HTML',
                reply_markup=laptop_brands_keyboard
            )
    
@router.message(RepairOrder.ENTER_CUSTOM_DEVICE)
async def process_custom_device(message: Message, state: FSMContext):
    await state.update_data(device_type=message.text)
    await state.set_state(RepairOrder.CHOOSE_BRAND)
    
    device_type = message.text.lower()
    if any(word in device_type for word in ['смартфон', 'телефон', 'phone', 'планшет', 'tablet']):
        await message.answer(
            text=BRAND_CHOICE_TEXT,
            parse_mode='HTML',
            reply_markup=phone_tablet_brands_keyboard
        )
    elif any(word in device_type for word in ['ноутбук', 'лэптоп', 'laptop', 'ноут']):
        await message.answer(
            text=BRAND_CHOICE_TEXT,
            parse_mode='HTML',
            reply_markup=laptop_brands_keyboard
        )
    else:
        await message.answer(
            text='Введите бренд устройства:',
            reply_markup=ReplyKeyboardRemove()
        )
    
@router.message(RepairOrder.CHOOSE_BRAND)
async def process_brand_selection(message: Message, state: FSMContext):
    data = await state.get_data()
    device_type = data.get('device_type', '')
    
    if ('Смартфон' in device_type or 'Планшет' in device_type) and message.text not in PHONE_TABLET_BRANDS:
        await message.answer(
            text="⚠️ <b>Пожалуйста, выберите бренд устройства из предложенных вариантов</b>\n\n" + BRAND_CHOICE_TEXT,
            parse_mode='HTML',
            reply_markup=phone_tablet_brands_keyboard
        )
        return 
    elif 'Ноутбук' in device_type and message.text not in LAPTOP_BRANDS:
        await message.answer(
            text="⚠️ <b>Пожалуйста, выберите бренд устройства из предложенных вариантов</b>\n\n" + BRAND_CHOICE_TEXT,
            parse_mode='HTML',
            reply_markup=phone_tablet_brands_keyboard
        )
        return 
    
    if message.text == '❓ Другой бренд':
        await state.set_state(RepairOrder.ENTER_CUSTOM_BRAND)
        await message.answer(
            text='Введите название бренда:',
            reply_markup=ReplyKeyboardRemove()
        )
        return 
    
    await state.update_data(brand=message.text)
    await state.set_state(RepairOrder.ENTER_MODEL)
    await message.answer(
        text='Введите модель устройства:',
        reply_markup=ReplyKeyboardRemove()
    )
    
@router.message(RepairOrder.ENTER_CUSTOM_BRAND)
async def process_custom_brand(message: Message, state: FSMContext):
    await state.update_data(brand=message.text)
    await state.set_state(RepairOrder.ENTER_MODEL)
    await message.answer(
        text='Введите модель устройства:',
        reply_markup=ReplyKeyboardRemove()
    )
    
@router.message(RepairOrder.ENTER_MODEL)
async def process_model(message: Message, state: FSMContext):
    await state.update_data(model=message.text)
    await state.set_state(RepairOrder.DESCRIBE_ISSUE)
    await message.answer(text='Опишите проблему:')
    
@router.message(RepairOrder.DESCRIBE_ISSUE)
async def process_issue(message: Message, state: FSMContext):
    await state.update_data(issue=message.text)
    await state.set_state(RepairOrder.ADD_MEDIA)
    await message.answer(
        'Прикрепите фото/видео проблемы (если нужно), '
        'или нажмите "Пропустить"',
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text='⏭️ Пропустить')],],
            resize_keyboard=True
        )
    )
  
'''  
@router.message(RepairOrder.ADD_MEDIA, F.text == '⏭️ Пропустить')
@router.message(RepairOrder.ADD_MEDIA, F.photo | F.video)
async def process_media(message: Message, state: FSMContext):
    if message.photo:
        await state.update_data(media=message.photo[-1].file_id)
    elif message.video:
        await state.update_data(media=message.video.file_id)
        
    await state.set_state(RepairOrder.ENTER_CONTACTS)
    await message.answer(
        text='Введите Ваши контактные данные (имя и номер телефона):',
        reply_markup=ReplyKeyboardRemove()
    )
'''

@router.message(RepairOrder.ADD_MEDIA)
async def handle_media_or_text(message: Message, state: FSMContext):
    if message.text == '⏭️ Пропустить':
        await state.update_data(media=None)
        await state.set_state(RepairOrder.ENTER_CONTACTS)
        await message.answer(
            text='Введите Ваши контактные данные (имя и номер телефона):',
            reply_markup=ReplyKeyboardRemove()
        )
    elif message.photo:
        await state.update_data(media=message.photo[-1].file_id)
        await state.set_state(RepairOrder.ENTER_CONTACTS)
        await message.answer(
            text='Введите Ваши контактные данные (имя и номер телефона):',
            reply_markup=ReplyKeyboardRemove()
        )
    elif message.video:
        await state.update_data(media=message.video.file_id)
        await state.set_state(RepairOrder.ENTER_CONTACTS)
        await message.answer(
            text='Введите Ваши контактные данные (имя и номер телефона):',
            reply_markup=ReplyKeyboardRemove()
        )
    else:
        await message.answer(
            text='Пожалуйста, прикрепите фото/видео проблемы или нажмите "Пропустить"',
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[[KeyboardButton(text='⏭️ Пропустить')]],
                resize_keyboard=True
            )
        )
    
@router.message(RepairOrder.ENTER_CONTACTS)
async def process_contacts(message: Message, state: FSMContext):
    await state.update_data(contacts=message.text)
    await state.set_state(RepairOrder.CONFIRM_ORDER)
    
    # получаем все данные
    data = await state.get_data()
    
    confirm_text = (
        "<b>📋 Проверьте данные заявки:</b>\n\n"
        f"📱 <b>Устройство:</b> {data.get('device_type', 'не указано')}\n"
        f"🏷 <b>Бренд:</b> {data.get('brand', 'не указан')}\n"
        f"🔢 <b>Модель:</b> {data.get('model', 'не указана')}\n"
        f"❗️ <b>Проблема:</b> {data.get('issue', 'не описана')}\n"
        f"📸 <b>Медиа:</b> {'приложено' if data.get('media') else 'нет'}\n"
        f"👤 <b>Контакты:</b> {data.get('contacts', 'не указаны')}\n\n"
        "Всё верно? Выберите действие ниже 👇"
    )
    
    await message.answer(text=confirm_text, parse_mode='HTML', reply_markup=confirm_keyboard)
    
@router.message(RepairOrder.CONFIRM_ORDER, F.text == '✅ Подтвердить заявку')
async def confirm_order(message: Message, state: FSMContext):
    data = await state.get_data()
    await state.clear()
    
    order_number = '#Z-1024' # должна быть заменена на логику генерации уникального номера заявки
    current_date = datetime.now().strftime("%d.%m.%Y")
    
    await message.answer(text=CONFIRM_MESSAGE.format(
            order_number=order_number,
            date=current_date
        ),
        parse_mode='HTML',
        reply_markup=reply_keyboard
    )
    
@router.message(RepairOrder.CONFIRM_ORDER, F.text == '✏️ Изменить данные')
async def edit_order(message: Message, state: FSMContext):
    current_data = await state.get_data()
    if 'media' in current_data:
        del current_data['media']
    await state.set_data(current_data)
    
    await state.set_state(RepairOrder.CHOOSE_DEVICE)
    await message.answer(
        text='Выберите тип устройства:',
        reply_markup=device_keyboard
    )

@router.message(RepairOrder.CONFIRM_ORDER, F.text == '❌ Отменить заявку')
async def cancel_order(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        text='Заявка отменена',
        reply_markup=reply_keyboard
    )
   
''' 
@router.message(F.text.casefold().contains('привет'))
async def greet_user(message: Message):
    await message.answer('Привет! Чем могу помочь?')
'''
    
@router.message(F.text == '👨🏼‍🔧 Информация о сервисе')    
async def service_info(message: Message):
    await message.answer(
        text=f"{SERVICE_INFO}",
        parse_mode='HTML',
        disable_web_page_preview=False,
    )
    
@router.message(F.text)
async def text_handler(message: Message):
    await message.answer(text='Простите, не совсем понял Вас 😔\n\nПожалуйста, выберите один из пунктов меню ниже 👇', reply_markup=reply_keyboard)
    
async def main():
    dp = Dispatcher()
    dp.include_router(router)
    
    await dp.start_polling(bot)
    
if __name__ == '__main__':
    asyncio.run(main())
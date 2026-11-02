# handlers/client/repair.py
# обработчики для ремонта

from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardRemove, ReplyKeyboardMarkup, KeyboardButton
from keyboards.client.common import reply_keyboard
from keyboards.client.repair import device_keyboard, DEVICE_TYPES, laptop_brands_keyboard, phone_tablet_brands_keyboard, PHONE_TABLET_BRANDS, LAPTOP_BRANDS, confirm_keyboard, edit_menu_keyboard, edit_device_keyboard
from aiogram.fsm.context import FSMContext 
from states.client.repair import RepairOrder
from texts import ClientMessages, BACK
from database import db
from datetime import datetime
from utils.album_buffer import add_to_album_buffer

router = Router()

# константы для ограничений длины 
MAX_DEVICE_TYPE_BRAND_LENGTH = 50
MAX_MODEL_NAME_LENGTH = 100
MAX_PHONE_LENGTH = 20

@router.message(F.text == '🛠️ Запись на ремонт')
async def start_repair_order(message: Message, state: FSMContext):
    await state.set_state(RepairOrder.CHOOSE_DEVICE)
    await message.answer(
        text=ClientMessages.REPAIR['start'],
        parse_mode='HTML',
        reply_markup=device_keyboard
    )
    await message.answer(
        text=ClientMessages.REPAIR['device_choice_start'] + ClientMessages.REPAIR['device_choice'],
        parse_mode='HTML'
    )
    
@router.message(RepairOrder.CHOOSE_DEVICE, F.text)
async def process_device_type(message: Message, state: FSMContext):
    data = await state.get_data()
    is_editing = data.get('editing', False)
    
    if message.text not in DEVICE_TYPES:
        await message.answer(
            text=ClientMessages.REPAIR['invalid_device'] + ClientMessages.REPAIR['device_choice'],
            parse_mode='HTML',
            reply_markup=device_keyboard
        )
        return
    
    if message.text == '↩️ Назад':
        await state.clear()
        await message.answer(text=BACK, parse_mode='HTML', reply_markup=reply_keyboard)
        return 
    
    elif message.text == '❓ Другое устройство':
        await state.set_state(RepairOrder.ENTER_CUSTOM_DEVICE)
        await message.answer(
            text=ClientMessages.REPAIR['enter_device'],
            parse_mode='HTML', 
            reply_markup=ReplyKeyboardRemove()
        )
    else:
        device_type = message.text[2:]
        device_type_id = await db.get_or_create_device_type(device_type)
    
        await state.update_data(device_type_id=device_type_id, device_type=device_type)
        
        if is_editing:
            await return_to_confirmation(message, state)
        else:
            await state.set_state(RepairOrder.CHOOSE_BRAND)
            
            if message.text == '📱 Смартфон' or message.text == '📋 Планшет':
                await message.answer(
                    text=ClientMessages.REPAIR['brand_choice_start'] + ClientMessages.REPAIR['brand_choice'],
                    parse_mode='HTML',
                    reply_markup=phone_tablet_brands_keyboard
                )
            elif message.text == '💻 Ноутбук':
                await message.answer(
                    text=ClientMessages.REPAIR['brand_choice_start'] + ClientMessages.REPAIR['brand_choice'],
                    parse_mode='HTML',
                    reply_markup=laptop_brands_keyboard
                )
    
@router.message(RepairOrder.ENTER_CUSTOM_DEVICE, F.text)
async def process_custom_device(message: Message, state: FSMContext):
    data = await state.get_data()
    is_editing = data.get('editing', False)
    
    # проверка длины типа устройства
    if len(message.text) > MAX_DEVICE_TYPE_BRAND_LENGTH:
        await message.answer(
            text=ClientMessages.REPAIR['invalid_device_type_length'].format(max_length=MAX_DEVICE_TYPE_BRAND_LENGTH),
            parse_mode='HTML'
        )
        return
    
    custom_type = message.text
    device_type_id = await db.get_or_create_device_type(custom_type)
    
    await state.update_data(device_type_id=device_type_id, device_type=custom_type)
    
    if is_editing:
        await return_to_confirmation(message, state)
    else:
        await state.set_state(RepairOrder.CHOOSE_BRAND)
    
        '''
        if any(word in custom_type.lower() for word in ['смартфон', 'телефон', 'phone', 'планшет', 'tablet']):
            await message.answer(
                text=Messages.REPAIR['brand_choice'],
                parse_mode='HTML',
                reply_markup=phone_tablet_brands_keyboard
            )
        elif any(word in custom_type.lower() for word in ['ноутбук', 'лэптоп', 'laptop', 'ноут']):
            await message.answer(
                text=Messages.REPAIR['brand_choice'],
                parse_mode='HTML',
                reply_markup=laptop_brands_keyboard
            )
        '''

        await message.answer(
            text=ClientMessages.REPAIR['enter_brand'],
            parse_mode='HTML', 
            reply_markup=ReplyKeyboardRemove()
        )
    
@router.message(RepairOrder.CHOOSE_BRAND, F.text)
async def process_brand_selection(message: Message, state: FSMContext):
    data = await state.get_data()
    is_editing = data.get('editing', False)
    
    device_type = data.get('device_type', '')
    
    if ('Смартфон' in device_type or 'Планшет' in device_type) and message.text not in PHONE_TABLET_BRANDS:
        await message.answer(
            text=ClientMessages.REPAIR['invalid_brand'] + ClientMessages.REPAIR['brand_choice'],
            parse_mode='HTML',
            reply_markup=phone_tablet_brands_keyboard
        )
        return 
    elif 'Ноутбук' in device_type and message.text not in LAPTOP_BRANDS:
        await message.answer(
            text=ClientMessages.REPAIR['invalid_brand'] + ClientMessages.REPAIR['brand_choice'],
            parse_mode='HTML',
            reply_markup=laptop_brands_keyboard
        )
        return 
    
    if message.text == '❓ Другой бренд':
        await state.set_state(RepairOrder.ENTER_CUSTOM_BRAND)
        await message.answer(
            text=ClientMessages.REPAIR['enter_brand'],
            parse_mode='HTML', 
            reply_markup=ReplyKeyboardRemove()
        )
        return 
    
    # проверка длины бренда
    if len(message.text) > MAX_DEVICE_TYPE_BRAND_LENGTH:
        await message.answer(
            text=ClientMessages.REPAIR['invalid_brand_length'].format(max_length=MAX_DEVICE_TYPE_BRAND_LENGTH),
            parse_mode='HTML'
        )
        return
    
    await state.update_data(brand=message.text)
    
    if is_editing:
        await return_to_confirmation(message, state)
    else:
        await state.set_state(RepairOrder.ENTER_MODEL)
        await message.answer(
            text=ClientMessages.REPAIR['enter_model'],
            parse_mode='HTML', 
            reply_markup=ReplyKeyboardRemove()
        )
    
@router.message(RepairOrder.ENTER_CUSTOM_BRAND, F.text)
async def process_custom_brand(message: Message, state: FSMContext):
    data = await state.get_data()
    is_editing = data.get('editing', False)
    
    # проверка длины бренда
    if len(message.text) > MAX_DEVICE_TYPE_BRAND_LENGTH:
        await message.answer(
            text=ClientMessages.REPAIR['invalid_brand_length'].format(max_length=MAX_DEVICE_TYPE_BRAND_LENGTH),
            parse_mode='HTML'
        )
        return
    
    await state.update_data(brand=message.text)
    
    if is_editing:
        await return_to_confirmation(message, state)
    else:
        await state.set_state(RepairOrder.ENTER_MODEL)
        await message.answer(
            text=ClientMessages.REPAIR['enter_model'],
            parse_mode='HTML', 
            reply_markup=ReplyKeyboardRemove()
        )
    
@router.message(RepairOrder.ENTER_MODEL, F.text)
async def process_model(message: Message, state: FSMContext):
    data = await state.get_data()
    is_editing = data.get('editing', False)
    
    # проверка длины модели
    if len(message.text) > MAX_MODEL_NAME_LENGTH:
        await message.answer(
            text=ClientMessages.REPAIR['invalid_model_length'].format(max_length=MAX_MODEL_NAME_LENGTH),
            parse_mode='HTML'
        )
        return
    
    await state.update_data(model=message.text)
    
    if is_editing:
        await return_to_confirmation(message, state)
    else:
        await state.set_state(RepairOrder.DESCRIBE_ISSUE)
        await message.answer(text=ClientMessages.REPAIR['describe_issue'], parse_mode='HTML')
    
@router.message(RepairOrder.DESCRIBE_ISSUE)
async def process_issue(message: Message, state: FSMContext):
    data = await state.get_data()
    is_editing = data.get('editing', False)
    
    await state.update_data(issue=message.text)
    
    if is_editing:
        await return_to_confirmation(message, state)
    else:
        await state.update_data(media_ids=[])
        await state.set_state(RepairOrder.ADD_MEDIA)
        await message.answer(
            text=ClientMessages.REPAIR['add_media'],
            parse_mode='HTML', 
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[[KeyboardButton(text='⏭️ Пропустить')],],
                resize_keyboard=True
            )
        )

@router.message(RepairOrder.ADD_MEDIA, F.media_group_id)
async def handle_media_album(message: Message, state: FSMContext):
    data = await state.get_data()
    is_editing = data.get('editing', False)
    
    album = await add_to_album_buffer(message.media_group_id, message)

    # если это не финальное сообщение альбома - не продолжаем
    if not album or len(album) < 2: # можно менять
        return
    
    media_ids = []

    for msg in album:
        if msg.photo:
            media_ids.append(msg.photo[-1].file_id)
        elif msg.video:
            media_ids.append(msg.video.file_id)

    await state.update_data(media_ids=media_ids)
    
    if is_editing:
        await return_to_confirmation(message, state)
    else:
        await state.set_state(RepairOrder.ENTER_CONTACTS)

        await message.answer(
            text=ClientMessages.REPAIR['enter_contacts'],
            parse_mode='HTML', 
            reply_markup=ReplyKeyboardRemove()
        )

   
@router.message(RepairOrder.ADD_MEDIA, (F.photo | F.video) & ~F.media_group_id) # исключение медиа из групп
async def handle_single_media(message: Message, state: FSMContext):
    data = await state.get_data()
    is_editing = data.get('editing', False)
    
    media_ids = []
    
    if message.photo:
        media_ids.append(message.photo[-1].file_id)
    elif message.video:
        media_ids.append(message.video.file_id)
        
    await state.update_data(media_ids=media_ids)
    
    if is_editing:
        await return_to_confirmation(message, state)
    else:
        await state.set_state(RepairOrder.ENTER_CONTACTS)
        
        await message.answer(
            text=ClientMessages.REPAIR['enter_contacts'],
            parse_mode='HTML', 
            reply_markup=ReplyKeyboardRemove()
        )
    
@router.message(RepairOrder.ADD_MEDIA, F.text)
async def skip_media(message: Message, state: FSMContext):
    data = await state.get_data()
    is_editing = data.get('editing', False)
    
    if message.text == '⏭️ Пропустить':
        await state.update_data(media_ids=[])
        
        if is_editing:
            await return_to_confirmation(message, state)
        else:
            await state.set_state(RepairOrder.ENTER_CONTACTS)
            await message.answer(
                text=ClientMessages.REPAIR['enter_contacts'],
                parse_mode='HTML', 
                reply_markup=ReplyKeyboardRemove()
            )
    else:
        await message.answer(
            text=ClientMessages.REPAIR['invalid_media'],
            parse_mode='HTML', 
            reply_markup=ReplyKeyboardMarkup(
                keyboard=[[KeyboardButton(text='⏭️ Пропустить')]],
                resize_keyboard=True
            )
        )    
    
@router.message(RepairOrder.ENTER_CONTACTS, F.text)
async def process_contacts(message: Message, state: FSMContext):
    data = await state.get_data()
    is_editing = data.get('editing', False)
    
    try:
        phone_parts = []
        name_parts = []
        
        for part in message.text.split():
            if any(c.isdigit() for c in part):
                phone_parts.append(part)
            else:
                name_parts.append(part)
        
        phone = ''.join(phone_parts)
        
        if not phone:
            raise ValueError('Номер телефона не указан')
        
        name = ' '.join(name_parts).strip()
        
        if not name:
            name = message.from_user.first_name or 'Не указано'
            
        # проверка длины имени
        if len(name) > MAX_MODEL_NAME_LENGTH:
            await message.answer(
                text=ClientMessages.REPAIR['invalid_name_length'].format(max_length=MAX_MODEL_NAME_LENGTH)
            )
            return
        
        normalized_phone = db.normalize_phone(phone)
        
        # проверка длины телефона после нормализации
        if len(normalized_phone) > MAX_PHONE_LENGTH:
            await message.answer(
                text=ClientMessages.REPAIR['invalid_phone_length'].format(max_length=MAX_PHONE_LENGTH)
            )
            return
        
        await state.update_data(contacts=normalized_phone, name=name)
        
        if is_editing:
            await return_to_confirmation(message, state)
        else:
            await state.set_state(RepairOrder.CONFIRM_ORDER)
            
            # получение всех данных
            data = await state.get_data()
            
            confirm_text = ClientMessages.REPAIR['confirm_text'].format(
                device_type=data.get('device_type', 'не указано'),
                brand=data.get('brand', 'не указан'),
                model=data.get('model', 'не указана'),
                issue=data.get('issue', 'не описана'),
                media_ids=len(data.get('media_ids', [])),
                name=data.get('name', 'имя не указано'),
                contacts=data.get('contacts', 'телефон не указан')
            ) 
            
            await message.answer(text=confirm_text, parse_mode='HTML', reply_markup=confirm_keyboard)
    except ValueError as e:
        await message.answer(ClientMessages.REPAIR['invalid_phone'].format(error=e), parse_mode='HTML')
    
@router.message(RepairOrder.CONFIRM_ORDER, F.text == '✅ Подтвердить заявку')
async def confirm_order(message: Message, state: FSMContext):
    data = await state.get_data()
    user = message.from_user
    
    '''
    # разбивка контактных данных
    contacts = data['contacts']
    try:
        # попытка разделить имя и телефон
        parts = contacts.split()
        if len(parts) >= 2:
            # имя - часть до цифр
            first_name = ' '.join(parts[:-1])
            phone = parts[-1]
        else:
            # если только одна часть - считается, что это телефон
            first_name = user.first_name or 'Не указано'
            phone = contacts
    except:
        first_name = user.first_name or 'Не указано'
        phone = contacts 
    '''
        
    # получение id типа устройства
    device_type_id = data['device_type_id']
        
    # получение или создание бренда с привязкой к типу устройства
    brand_id = await db.get_or_create_brand(data['brand'], device_type_id)
    
    contact_id = await db.add_client_contact(
        tg_id=user.id,
        name=data['name'],
        phone=data['contacts']
    )
    
    order_id = await db.create_repair_order(
        contact_id=contact_id,
        data={
            'brand_id': brand_id,
            'device_type_id': data['device_type_id'],
            'model': data['model'],
            'problem': data['issue'],
            'media_ids': data.get('media_ids', [])
        }
    )
    
    order_number = await db.get_order_number(order_id)
    
    await state.clear()
    
    current_date = datetime.now().strftime("%d.%m.%Y")
    
    await message.answer(text=ClientMessages.REPAIR['confirm_order'].format(
            order_number=order_number,
            date=current_date
        ),
        parse_mode='HTML',
        reply_markup=reply_keyboard
    )
    
@router.message(RepairOrder.CONFIRM_ORDER, F.text == '✏️ Изменить данные')
async def edit_order(message: Message, state: FSMContext):
    # установка флага редактирования
    await state.update_data(editing=True)
    
    await state.set_state(RepairOrder.EDIT_MENU)
    
    await message.answer(
        text=ClientMessages.REPAIR['edit_menu'],
        parse_mode='HTML',
        reply_markup=edit_menu_keyboard
    )

@router.message(RepairOrder.CONFIRM_ORDER, F.text == '❌ Отменить заявку')
async def cancel_order(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        text=ClientMessages.REPAIR['order_canceled'],
        parse_mode='HTML', 
        reply_markup=reply_keyboard
    )
    
@router.message(RepairOrder.EDIT_MENU,F.text == '📱 Тип устройства')
async def edit_device_type(message: Message, state: FSMContext):
    await state.set_state(RepairOrder.CHOOSE_DEVICE)
    await message.answer(
        text=ClientMessages.REPAIR['device_choice_start'] + ClientMessages.REPAIR['device_choice'],
        parse_mode='HTML',
        reply_markup=edit_device_keyboard
    )

@router.message(RepairOrder.EDIT_MENU, F.text == '🏷️ Бренд')
async def edit_brand(message: Message, state: FSMContext):
    await state.set_state(RepairOrder.CHOOSE_BRAND)
        
    data = await state.get_data()    
    device_type = data.get('device_type', '')
    
    if 'Смартфон' in device_type or 'Планшет' in device_type:
        await message.answer(
            text=ClientMessages.REPAIR['brand_choice_start'] + ClientMessages.REPAIR['brand_choice'],
            parse_mode='HTML',
            reply_markup=phone_tablet_brands_keyboard
        )
    elif 'Ноутбук' in device_type:
        await message.answer(
            text=ClientMessages.REPAIR['brand_choice_start'] + ClientMessages.REPAIR['brand_choice'],
            parse_mode='HTML',
            reply_markup=laptop_brands_keyboard
        )
    else:
        await state.set_state(RepairOrder.ENTER_CUSTOM_BRAND)
        await message.answer(
            text=ClientMessages.REPAIR['enter_brand'],
            parse_mode='HTML', 
            reply_markup=ReplyKeyboardRemove()
        )

@router.message(RepairOrder.EDIT_MENU, F.text == '🔢 Модель')
async def edit_model(message: Message, state: FSMContext):
    await state.set_state(RepairOrder.ENTER_MODEL)
    await message.answer(
        text=ClientMessages.REPAIR['enter_model'],
        parse_mode='HTML', 
        reply_markup=ReplyKeyboardRemove()
    )

@router.message(RepairOrder.EDIT_MENU, F.text == '❗️ Проблема')
async def edit_issue(message: Message, state: FSMContext):
    await state.set_state(RepairOrder.DESCRIBE_ISSUE)
    await message.answer(
        text=ClientMessages.REPAIR['describe_issue'],
        parse_mode='HTML', 
        reply_markup=ReplyKeyboardRemove()
    )

@router.message(RepairOrder.EDIT_MENU, F.text == '📸 Фото/Видео')
async def edit_media(message: Message, state: FSMContext):
    await state.set_state(RepairOrder.ADD_MEDIA)
    await message.answer(
        text=ClientMessages.REPAIR['add_media'],
        parse_mode='HTML', 
        reply_markup=ReplyKeyboardMarkup(
            keyboard=[[KeyboardButton(text='⏭️ Пропустить')]],
            resize_keyboard=True
        )
    )

@router.message(RepairOrder.EDIT_MENU, F.text == '👤 Контакты')
async def edit_contacts(message: Message, state: FSMContext):
    await state.set_state(RepairOrder.ENTER_CONTACTS)
    await message.answer(
        text=ClientMessages.REPAIR['enter_contacts'],
        parse_mode='HTML', 
        reply_markup=ReplyKeyboardRemove()
    )
        
async def return_to_confirmation(message: Message, state: FSMContext):
    """возвращает к подтверждению заявки"""
    # Убираем флаг редактирования
    await state.update_data(editing=False)
    await state.set_state(RepairOrder.CONFIRM_ORDER)
    
    data = await state.get_data()
    
    confirm_text = ClientMessages.REPAIR['confirm_text'].format(
        device_type=data.get('device_type', 'не указано'),
        brand=data.get('brand', 'не указан'),
        model=data.get('model', 'не указана'),
        issue=data.get('issue', 'не описана'),
        media_ids=len(data.get('media_ids', [])),
        name=data.get('name', 'имя не указано'),
        contacts=data.get('contacts', 'телефон не указан')
    )
    
    await message.answer(
        text=confirm_text,
        parse_mode='HTML',
        reply_markup=confirm_keyboard
    )
    
@router.message(RepairOrder.EDIT_MENU, F.text == '↩️ Назад')
async def back_to_confirmation_from_menu(message: Message, state: FSMContext):
    data = await state.get_data()
    if data.get('editing'):
        await return_to_confirmation(message, state)
        
@router.message(RepairOrder.EDIT_MENU, 
    ~F.text.in_([
        '📱 Тип устройства', '🏷️ Бренд', '🔢 Модель', 
        '❗️ Проблема', '📸 Фото/Видео', '👤 Контакты',
        '↩️ Назад',
    ])
)
async def handle_unknown_edit_commands(message: Message, state: FSMContext):
    data = await state.get_data()
    if data.get('editing'):
        await message.answer(
            text=ClientMessages.REPAIR['invalid_edit_menu'],
            parse_mode='HTML',
            reply_markup=edit_menu_keyboard
        )
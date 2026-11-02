# texts.py
# текста

from datetime import datetime

def get_greeting():
    hour = datetime.now().hour
    if 6 <= hour < 12:
        return '🌅 Доброе утро'
    elif 12 <= hour < 18:
        return '🌤 Добрый день'
    elif 18 <= hour <= 23:
        return '🌇 Добрый вечер'
    else:
        return '🌙 Доброй ночи'
    
# статусы заказов
STATUSES = {
    'new': '<tg-emoji emoji-id="5413704112220949842">🕒</tg-emoji> Ожидает приёма',
    'in_diagnostics': '<tg-emoji emoji-id="5188217332748527444">🔍</tg-emoji> В диагностике',
    'in_repair': '<tg-emoji emoji-id="5413398757226076065">🛠️</tg-emoji> В ремонте',
    'waiting_to_be_issued': '<tg-emoji emoji-id="5454096630372379732">☑️</tg-emoji> Готов к выдаче',
    'issued': '📦 Выдан',
    'failure': '<tg-emoji emoji-id="5465665476971471368">❌</tg-emoji> Отказ от ремонта',
    'unknown': '<tg-emoji emoji-id="5436113877181941026">❓</tg-emoji> Неизвестный статус'
}

ERRORS_MEDIA = '<tg-emoji emoji-id="5467928559664242360">❗️</tg-emoji> Сейчас я не могу обработать отправленный Вами медиа-файл\n\nПожалуйста, повторите попытку'

BACK = '<tg-emoji emoji-id="5264727218734524899">🔄</tg-emoji> Возвращаюсь в главное меню'

INVALID_PHONE = '📵 Неверный формат телефона. Пример: +79161234567'

ORDER_NOT_FOUND = '<tg-emoji emoji-id="5465665476971471368">❌</tg-emoji> Заявка не найдена. Проверьте правильность данных'

# NO_MEDIA = '❌ Не удалось загрузить вложения'

INVALID_MEDIA = '⚠️ Ошибка при отправке медиа: {e}'


class ClientMessages:
    # общие текста
    START = """{greeting}, <b>{username}</b>! <tg-emoji emoji-id="5472055112702629499">👋</tg-emoji>

Я — <b>бот сервисного центра <i>Express Сервис</i></b> <tg-emoji emoji-id="5462921117423384478">🔧</tg-emoji>

Готов помочь Вам с любыми вопросами по ремонту — быстро и удобно.

Вот что я могу предложить:

<tg-emoji emoji-id="5413398757226076065">🛠️</tg-emoji> <b>Записаться</b> на ремонт  
<tg-emoji emoji-id="5334544901428229844">ℹ️</tg-emoji> <b>Узнать информацию</b> о сервисе  
<tg-emoji emoji-id="5451732530048802485">⌛️</tg-emoji> <b>Посмотреть историю</b> заявок  
<tg-emoji emoji-id="5436113877181941026">❓</tg-emoji> <b>Получить ответы</b> на частые вопросы  
<tg-emoji emoji-id="5188217332748527444">🔍</tg-emoji> <b>Проверить статус</b> ремонта

Выберите нужное действие в меню ниже <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>
"""

    HELP = """<tg-emoji emoji-id="5436113877181941026">❓</tg-emoji> <b>Справка по боту сервисного центра <i>Express Сервис</i></b>

Здесь Вы можете:

<tg-emoji emoji-id="5413398757226076065">🛠️</tg-emoji> <b>Оформить заявку</b> на ремонт  
<tg-emoji emoji-id="5451732530048802485">⌛️</tg-emoji> <b>Просмотреть историю</b> обращений  
<tg-emoji emoji-id="5334544901428229844">ℹ️</tg-emoji> <b>Получить информацию</b> о сервисе 
<tg-emoji emoji-id="5436113877181941026">❓</tg-emoji> <b>Узнать ответы</b> на популярные вопросы  
<tg-emoji emoji-id="5188217332748527444">🔍</tg-emoji> <b>Проверить статус</b> ремонта

Просто выберите нужный пункт в меню ниже <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>
"""
    
    SERVICE_INFO = """<b>Добро пожаловать в сервисный центр Express Сервис!</b> <tg-emoji emoji-id="5462921117423384478">🔧</tg-emoji>

<tg-emoji emoji-id="5264733042710181045">🏢</tg-emoji> <b>Адрес:</b>
<i>г. Москва, ул. Нагорная, д. 30, корп. 1</i>
(10 минут от м. Нагорная <tg-emoji emoji-id="5370940686222766747">🚇</tg-emoji>)

<tg-emoji emoji-id="5413704112220949842">🕒</tg-emoji> <b>Режим работы:</b>
<b>Ежедневно</b> с 10:00 до 20:00

<tg-emoji emoji-id="5467539229468793355">📞</tg-emoji> <b>Контактный телефон:</b>
+7 (999) 111-45-79

<tg-emoji emoji-id="5391032818111363540">📍</tg-emoji> <b>Мы на карте:</b>
<a href="https://yandex.ru/maps/-/CHDU6TlF">Открыть в Яндекс Картах</a>
"""
    
    ERRORS = 'Простите, не совсем понял Вас <tg-emoji emoji-id="5370781385885751708">😔</tg-emoji>\n\nПожалуйста, выберите один из пунктов меню ниже <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>'
    
    ACCESS_FORBIDDEN = '<tg-emoji emoji-id="5463358164705489689">⛔</tg-emoji> Доступ запрещён!'
    
    MEDIA_CAPTION = '<tg-emoji emoji-id="5377844313575150051">📎</tg-emoji> Вложения к заявке 📋 {order_number}'
    
    BACK_TO_ORDER = 'Для возврата к заявке нажмите кнопку ниже <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>'
    
    ORDER_NOT_FOUND = 'Данные заявки не найдены'
    
    # текста для ремонта
    REPAIR = {
        'start': '<tg-emoji emoji-id="5462921117423384478">🔧</tg-emoji> <b>Давайте оформим заявку на ремонт</b>\n\n',
        'device_choice_start': '<b><tg-emoji emoji-id="5407025283456835913">📱</tg-emoji> Выберите тип устройства</b>\n\n',
        'device_choice': 'Укажите, что Вы хотите отремонтировать. Если нужного варианта нет — нажмите <i>«Другое устройство»</i>',
        
        'brand_choice_start': '<b>🏷️ Укажите бренд устройства</b>\n\n',
        'brand_choice': 'Выберите бренд из списка или нажмите <i>«Другой бренд»</i>, чтобы ввести вручную',
        
        'confirm_order': """<b><tg-emoji emoji-id="5980965508432793259">✅</tg-emoji> Ваша заявка успешно оформлена!</b>

<tg-emoji emoji-id="5195443056878308525">🆔</tg-emoji> <b>Номер:</b> <code>{order_number}</code> 
<tg-emoji emoji-id="5431897022456145283">📅</tg-emoji> <b>Дата:</b> {date}

<tg-emoji emoji-id="5391032818111363540">📍</tg-emoji> <b>Адрес сервиса:</b> г. Москва, ул. Нагорная, д. 30, корп. 1  
<tg-emoji emoji-id="5413704112220949842">🕒</tg-emoji> <b>Режим работы:</b> ежедневно с 10:00 до 20:00  
<tg-emoji emoji-id="5467539229468793355">📞</tg-emoji> <b>Контактный телефон:</b> +7 (999) 111-45-79

<b>Что дальше?</b>
<tg-emoji emoji-id="5197397670724912036">1️⃣</tg-emoji> Подходите в сервис в удобное время  
<tg-emoji emoji-id="5197250993296785376">2️⃣</tg-emoji> Назовите номер заявки  
<tg-emoji emoji-id="5195203805725084605">3️⃣</tg-emoji> Получите диагностику и расчёт стоимости

Спасибо, что выбрали нас! <tg-emoji emoji-id="5370738629486319646">😊</tg-emoji>""",

        'invalid_device': "⚠️ <b>Пожалуйста, выберите тип устройства из предложенных вариантов</b>\n\n",
        'enter_device': '<tg-emoji emoji-id="5334673106202010226">✏️</tg-emoji> Введите тип Вашего устройства',
        'invalid_brand': "⚠️ <b>Пожалуйста, выберите бренд устройства из предложенных вариантов</b>\n\n",
        'enter_brand': '<tg-emoji emoji-id="5470060791883374114">✍🏻</tg-emoji> Введите название бренда',
        'enter_model': '<tg-emoji emoji-id="5465300082628763143">💬</tg-emoji> Уточните модель устройства',
        'describe_issue': '<tg-emoji emoji-id="5334882760735598374">📝</tg-emoji> Опишите, в чём проблема',
        'invalid_media': '⚠️ Пожалуйста, прикрепите фото/видео проблемы или нажмите "Пропустить"',
        'add_media': '<tg-emoji emoji-id="5377844313575150051">📎</tg-emoji> Прикрепите фото/видео проблемы (если нужно), или нажмите "Пропустить"',
        'invalid_phone': '⚠️ {error}\n\nПожалуйста, введите имя и телефон в формате: <b>Иван +79161234567</b>',
        'enter_contacts': '<tg-emoji emoji-id="5373012449597335010">👤</tg-emoji> Укажите Ваши контактные данные: имя и номер телефона (например, Иван +79161234567)',
        'order_canceled': '🙅🏼‍♂️ Заявка отменена',
        'edit_menu': '<tg-emoji emoji-id="5812116007426199314">⚙️</tg-emoji> Выберите пункт для изменения',
        'invalid_edit_menu': '⚠️ Пожалуйста, выберите один из пунктов меню редактирования ниже <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>',
        
        'confirm_text': '''<b>📋 Проверьте данные заявки:</b>
        
<tg-emoji emoji-id="5407025283456835913">📱</tg-emoji> <b>Устройство:</b> {device_type}
🏷 <b>Бренд:</b> {brand}
🔢 <b>Модель:</b> {model}
<tg-emoji emoji-id="5467928559664242360">❗️</tg-emoji> <b>Проблема:</b> {issue}
<tg-emoji emoji-id="5235837920081887219">📸</tg-emoji> <b>Фото/видео:</b> {media_ids} файл(а/ов)
<tg-emoji emoji-id="5373012449597335010">👤</tg-emoji> <b>Контакты:</b> {name} {contacts}
            
Всё верно? Выберите действие ниже <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>''',

        'invalid_device_type_length': '⚠️ Слишком длинное название типа устройства.\n\n<tg-emoji emoji-id="5237808360882977239">✂️</tg-emoji> Пожалуйста, сократите его до {max_length} символов',
        'invalid_brand_length': '⚠️ Слишком длинное название бренда.\n\n<tg-emoji emoji-id="5237808360882977239">✂️</tg-emoji> Пожалуйста, сократите его до {max_length} символов',
        'invalid_model_length': '⚠️ Слишком длинное название модели устройства.\n\n<tg-emoji emoji-id="5237808360882977239">✂️</tg-emoji> Пожалуйста, сократите его до {max_length} символов',
        'invalid_name_length': '⚠️ Слишком длинное имя.\n\n<tg-emoji emoji-id="5237808360882977239">✂️</tg-emoji> Пожалуйста, сократите его до {max_length} символов',
        'invalid_phone_length': '⚠️ Слишком длинный номер телефона.\n\n<tg-emoji emoji-id="5237808360882977239">✂️</tg-emoji> Пожалуйста, сократите его до {max_length} символов',
    }
    
    # текста для отслеживания заказов
    TRACKING = {
        'start': '<tg-emoji emoji-id="5424885441100782420">👀</tg-emoji> Введите номер заявки (например, Z-0101-1) или Ваш телефон',
        'no_orders': '<tg-emoji emoji-id="5462882007451185227">🚫</tg-emoji> Активных заявок не найдено',
        # 'order_not_found': "❌ Заявка не найдена. Проверьте правильность данных",
        # 'invalid_phone': "📵 Неверный формат телефона. Пример: +79161234567",
        # 'tracking_error': "⚠️ Произошла ошибка при обработке запроса",
        'orders_header': "📋 Ваши <b>активные</b> заявки:",
        'order_details': """<tg-emoji emoji-id="5195443056878308525">🆔</tg-emoji> <code>{order_number}</code>
<b>Статус:</b> {status_text}

<tg-emoji emoji-id="5431897022456145283">📅</tg-emoji> <b>Дата создания:</b> {date}
<tg-emoji emoji-id="5407025283456835913">📱</tg-emoji> <b>Устройство:</b> {device}""",
        'single_order': """📋 <b>Заявка <code>{order_number}</code></b>

<b>Статус:</b> {status_text}

<tg-emoji emoji-id="5431897022456145283">📅</tg-emoji> <b>Дата создания:</b> {date}
<tg-emoji emoji-id="5407025283456835913">📱</tg-emoji> <b>Устройство:</b> {device}"""
    }
    
    # текста для истории заявок
    HISTORY = {
        'start': '<tg-emoji emoji-id="5467539229468793355">📞</tg-emoji> Введите Ваш номер телефона',
        'no_orders': '<tg-emoji emoji-id="5465665476971471368">❌</tg-emoji> У Вас нет ни одной заявки',
        # 'invalid_phone': '📵 Неверный формат телефона. Пример: +79161234567',
        'orders_history': '📋 <b>История Ваших заявок:</b>',
        # 'year_header': "\n\n<b>——— {year} год ———</b>",
        'order_info': """<tg-emoji emoji-id="5195443056878308525">🆔</tg-emoji> <code>{order_number}</code>
<tg-emoji emoji-id="5407025283456835913">📱</tg-emoji> Устройство: {device_type} {brand} {model}
Статус: {status}
<tg-emoji emoji-id="5431897022456145283">📅</tg-emoji> Дата создания: {created_date}
<tg-emoji emoji-id="5411520005386806155">🏁</tg-emoji> Дата завершения: {completed_date}\n""",
        'not_completed': "Ещё в работе",
    }
    
    # текста для часто задаваемых вопросов
    FAQ = {
        'faq_choice_start': '<b><tg-emoji emoji-id="5228807157402586283">🙋🏼‍♂️</tg-emoji> Выберите интересующий Вас вопрос</b>\n\n',
        'faq_choice': 'Выберите вопрос из списка или нажмите <i>«Свой вопрос»</i>, чтобы ввести вручную',
        'what_repair': '<tg-emoji emoji-id="5413398757226076065">🛠️</tg-emoji> Мы ремонтируем:\n- Смартфоны <tg-emoji emoji-id="5407025283456835913">📱</tg-emoji>\n- Планшеты 📋\n- Ноутбуки <tg-emoji emoji-id="5431376038628171216">💻</tg-emoji>\n- Компьютеры 🖥️\n\nЕсли Вашего устройства нет в списке - уточните у администратора',
        'diagnostic_cost': '<tg-emoji emoji-id="5375296873982604963">💰</tg-emoji> Диагностика бесплатна, если Вы ремонтируете устройство у нас.\nПри отказе от ремонта - 500 руб',
        'repair_time': "⏱️ Обычно ремонт занимает:\n- Простые случаи: 1-2 дня\n- Сложные случаи: 3-5 дней\n\n⛏️ Точные сроки назовёт мастер после диагностики",
        'ask_admin': "📩 Напишите Ваш вопрос или прикрепите фото/видео (если нужно), и я перешлю его администратору. Он ответит Вам в ближайшее время",
        'question_sent': '<tg-emoji emoji-id="5980965508432793259">✅</tg-emoji> Ваш вопрос отправлен администратору! Ожидайте ответа',
        'question_sent_media': '\n\n<tg-emoji emoji-id="5377844313575150051">📎</tg-emoji> Ваши медиа-файлы прикреплены к вопросу',
        # 'admin_notified': "👤 Новый вопрос от пользователя:\n\n{question}\n\nID: {user_id}\nИмя: {user_name}",
        'invalid_input': "<b>⚠️ Пожалуйста, выберите вопрос из предложенных вариантов</b>\n\n",
        'invalid_ask_question_media': '⚠️ Пожалуйста, добавьте текст в подпись при отправке вопроса с медиа',
        'question_canceled': '🙅🏼‍♂️ Вопрос отменён',
        'admin_answer': '<tg-emoji emoji-id="5454113432284446338">✉️</tg-emoji> Ответ от администратора:\n\n{message}',
        'answer_client': '<tg-emoji emoji-id="5470060791883374114">✍️</tg-emoji> Напишите ответ клиенту. Вы можете прикрепить фото/видео',
        'answer_canceled': '🙅🏼‍♂️ Ответ отменён',
        'answer_sent': '<tg-emoji emoji-id="5980965508432793259">✅</tg-emoji> Ответ отправлен клиенту',
        'invalid_answer': '<tg-emoji emoji-id="5465665476971471368">❌</tg-emoji> Не удалось отправить ответ: {e}',
        'admin_question_header': '❓ <b>Новый вопрос</b>',  
        'user_info': '👤 <b>Пользователь:</b> @{username}',  
        'user_info_fallback': '<tg-emoji emoji-id="5373012449597335010">👤</tg-emoji> <b>ID пользователя:</b> <code>{user_id}</code>', 
        'question_not_found': 'Вопрос не найден',
        'no_media': 'Нет медиа для просмотра',
        'media_caption': '📎 Вложения к вопросу',
        'back': 'Для возврата к вопросу нажмите кнопку ниже <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>',
    }
    
class AdminMessages:
    # общие текста
    START = """{greeting}, <b>{username}</b>! <tg-emoji emoji-id="5472055112702629499">👋</tg-emoji>

Добро пожаловать в <b>админ-панель</b> сервисного центра <i>Express Сервис</i> <tg-emoji emoji-id="5462921117423384478">🔧</tg-emoji>

Здесь Вы можете:

📋 <b>Просматривать список</b> заявок  
<tg-emoji emoji-id="5188217332748527444">🔍</tg-emoji> <b>Искать</b> заявки по номеру или телефону клиента 
<tg-emoji emoji-id="5431577498364158238">📊</tg-emoji> <b>Анализировать статистику</b> по обращениям  
<tg-emoji emoji-id="5372926953978341366">👥</tg-emoji> <b>Управлять администраторами</b>

Выберите нужное действие из меню ниже <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>
"""
    INVALID_FILTER_CHOICE = '⚠️ Пожалуйста, выберите фильтр для заявок из предложенных вариантов ниже <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>'
    
    INVALID_STATS_CHOICE = '⚠️ Пожалуйста, выберите период для статистики из предложенных вариантов ниже <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>'
    
    # текста для списков заявок
    ORDERS = {
        'filter_choice': '<tg-emoji emoji-id="5431736674147114227">🗂️</tg-emoji> Выберите фильтр для заявок',
        'no_orders': '<tg-emoji emoji-id="5465665476971471368">❌</tg-emoji> Нет заявок с таким статусом',
        # 'no_media': '❌ Не удалось загрузить вложения',
        'back': 'Для возврата к заявке нажмите кнопку ниже <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>',
        'message_client': '<tg-emoji emoji-id="5470060791883374114">✍️</tg-emoji> <b>Отправьте ответ клиенту по заявке 📋 <code>{order_number}</code></b>\n\n Вы можете отправить текст, фото или видео с подписью',
        
        'order_details': """📋 Заявка <code>{order_number}</code>
<tg-emoji emoji-id="5407025283456835913">📱</tg-emoji> <b>Устройство:</b> {device_type} {brand} {model}
<tg-emoji emoji-id="5467928559664242360">❗️</tg-emoji> <b>Проблема:</b> {problem}
<tg-emoji emoji-id="5373012449597335010">👤</tg-emoji> <b>Клиент:</b> {client_name} ({client_phone})
<b>Статус:</b> {status}
<tg-emoji emoji-id="5431897022456145283">📅</tg-emoji> <b>Создана:</b> {created_at}""",

        'order_details_completed': '\n<tg-emoji emoji-id="5411520005386806155">🏁</tg-emoji> <b>Завершена:</b> {completed_at}',
        'media_caption': '📎 Вложения к заявке 📋 {order_number}',
        # 'invalid_media': '⚠️ Ошибка при отправке медиа: {e}',
        'change_status': 'Статус Вашей заявки 📋 <code>{order_number}</code> изменён на: {status}',
        'status_update': 'Статус обновлён!',
        'admin_message': '📩 Сообщение от администратора по заявке 📋 <code>{order_number}</code>:\n\n{message}',
        'invalid_admin_message': '⚠️ Ошибка при отправке: {e}',
        'del_order_completed': 'Заявка удалена!',
        'order_completed_message': '<tg-emoji emoji-id="5980965508432793259">✅</tg-emoji> Ваша заявка 📋 <code>{order_number}</code> завершена!',
        'invalid_order_completed_message': '⚠️ Не удалось уведомить клиента: {e}',
        'order_completed': 'Заявка завершена!',
        
        'rating_request': '''<tg-emoji emoji-id="5370867268051806190">🫂</tg-emoji> <b>Нам важно Ваше мнение!</b>

Пожалуйста, оцените нашу работу — от 1 до 5 <tg-emoji emoji-id="5463289097336405244">⭐️</tg-emoji>''',

        'rating_thanks_low': '''Спасибо за Вашу оценку {rating}<tg-emoji emoji-id="5463289097336405244">⭐️</tg-emoji> Нам жаль, что мы не оправдали Ваши ожидания <tg-emoji emoji-id="5370781385885751708">😔</tg-emoji>

Мы обязательно разберёмся в ситуации и улучшим качество обслуживания.

Если у Вас есть пожелания или комментарии - напишите их здесь <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>
Либо нажмите "Пропустить"''',

    'rating_thanks_high': '''Спасибо за Вашу оценку {rating}<tg-emoji emoji-id="5463289097336405244">⭐️</tg-emoji>! Нам приятно знать, что Вы остались довольны <tg-emoji emoji-id="5370738629486319646">😊</tg-emoji>
    
Если не затруднит, поделитесь своим впечатлением на Яндекс Картах — это помогает нашему сервису становиться лучше <tg-emoji emoji-id="5469645992531862101">🙌🏻</tg-emoji>
<a href="https://yandex.ru/maps/org/express_servis/37183470116/reviews/?ll=37.597298%2C55.675514&z=16"><tg-emoji emoji-id="5242500561114266020">📌</tg-emoji> Оставить отзыв</a>''',

        'feedback_thanks': 'Спасибо за Ваш отзыв! <tg-emoji emoji-id="5465300082628763143">💬</tg-emoji> Нам очень важно Ваше мнение — мы обязательно учтём его, чтобы стать ещё лучше <tg-emoji emoji-id="5469645992531862101">🙌🏻</tg-emoji>',
        'skip_feedback_thanks': 'Хорошо, спасибо за оценку! <tg-emoji emoji-id="5472189549473963781">🙏🏻</tg-emoji>',
        'feedback_order': '<tg-emoji emoji-id="5465300082628763143">💬</tg-emoji> Новый отзыв по заявке <code>{order_number}</code> от клиента @{client_username}:\n\n{message}',
        'invalid_feedback': '⚠️ Ошибка при обработке отзыва: {e}',
        'not_change_order_status': 'Статус не изменился',
        'del_order': '<tg-emoji emoji-id="5465665476971471368">❌</tg-emoji> <b>Заявка удалена</b>',
        'feedback_sent': '<tg-emoji emoji-id="5980965508432793259">✅</tg-emoji> Ответ отправлен',
        'invalid_feedback_sent': '<tg-emoji emoji-id="5465665476971471368">❌</tg-emoji> Ошибка при отправке: {e}',
        'feedback_canceled': '🙅🏼‍♂️ Ответ отменён',
        'orders_not_found': '<tg-emoji emoji-id="5462882007451185227">🚫</tg-emoji> Заявок по этому телефону не найдено',
        'tracking_start': '<tg-emoji emoji-id="5424885441100782420">👀</tg-emoji> Введите номер заявки (например, Z-0101-1) или номер телефона клиента'
    }
    
    # текста для переключения режимов
    MODE_SWITCHER = {
        'client_mode': "🙋 Вы перешли в <b>клиентский режим</b>\n\nЧтобы вернуться в админ-панель, используйте команду <code>/admin_mode</code>",
        'admin_mode': '<tg-emoji emoji-id="5472308992514464048">🔐</tg-emoji> Вы вернулись в <b>админ-панель</b>'
    }
    
    # текста для управления администраторами 
    MANAGEMENT = {
        'new_admin_id': '''<tg-emoji emoji-id="5226945370684140473">➕</tg-emoji> Введите <b>ID нового администратора</b>
        
<b>Примечание:</b> Telegram ID можно узнать с помощью бота @AmveraID_bot''',
        'del_admin_id': '<tg-emoji emoji-id="5229113891081956317">➖</tg-emoji> Введите <b>ID администратора</b>, которого Вы хотите удалить',
        'admin_added': '<tg-emoji emoji-id="5980965508432793259">✅</tg-emoji>Администратор с ID <code>{admin_id}</code> (@{username}) успешно добавлен',
        'admin_removed': '<tg-emoji emoji-id="5980965508432793259">✅</tg-emoji> Администратор с ID <code>{admin_id}</code> (@{username}) успешно удалён',
        'invalid_id': '<tg-emoji emoji-id="5465665476971471368">❌</tg-emoji> Неверный формат ID. Пожалуйста, введите числовое значение ID',
        'admins_list_header': "📋 Список администраторов:\n\n",
        'admin_info': '<tg-emoji emoji-id="5195443056878308525">🆔</tg-emoji> ID: <code>{admin_id}</code>\n<tg-emoji emoji-id="5373012449597335010">👤</tg-emoji> Username: @{username}\n\n',
        'admin_exists': '<tg-emoji emoji-id="5465665476971471368">❌</tg-emoji> Пользователь с ID <code>{admin_id}</code> уже является администратором',
        'admin_not_found': '<tg-emoji emoji-id="5465665476971471368">❌</tg-emoji> Администратор с ID <code>{admin_id}</code> не найден',
        'no_admins': '<tg-emoji emoji-id="5465665476971471368">❌</tg-emoji> Нет зарегистрированных администраторов',
        'cannot_del_yourself': '🛑 Нельзя удалить самого себя!',
        'new_admin_notification': """<tg-emoji emoji-id="5242628160297641831">🔔</tg-emoji> <b>Вы получили права администратора!</b>

Теперь у Вас есть доступ к админ-панели сервисного центра.

Используйте команды меню или клавиатуру ниже <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>, чтобы начать работать в режиме администратора""",
        'removed_admin_notification': """<tg-emoji emoji-id="5242628160297641831">🔔</tg-emoji> <b>Ваши права администратора были отозваны</b>

Теперь у Вас есть доступ только к клиентским функциям бота.

Используйте команды меню или клавиатуру ниже <tg-emoji emoji-id="5470177992950946662">👇</tg-emoji>, чтобы продолжить работу в клиентском режиме"""
    }
    
    # текста для статистики
    STATS = {
        'menu': '<tg-emoji emoji-id="5373001317042101552">📈</tg-emoji> Выберите интересующий период',
        'stats_header': '<tg-emoji emoji-id="5431577498364158238">📊</tg-emoji> <b>Статистика за {period}</b>\n\n',
        'orders_count': '📋 <b>Количество заявок:</b> {count}',
        'avg_repair_time': '⏱ <b>Среднее время ремонта:</b> {avg_time} дн.',
        'avg_rating': '<tg-emoji emoji-id="5463289097336405244">⭐️</tg-emoji> <b>Средняя оценка клиентов:</b> {avg_rating}',
        'no_data': '📭 Данных за выбранный период нет',
    }
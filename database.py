# database.py
# база данных

from datetime import datetime
import asyncpg
import re
from typing import Optional

class Database:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None

    async def connect(self, dsn: str):
        self.pool = await asyncpg.create_pool(dsn)
        
    async def add_client_contact(self, tg_id: int, name: str, phone: str):
        # нормализация номера телефона
        normalized_phone = self.normalize_phone(phone)
        
        async with self.pool.acquire() as conn:
            async with conn.transaction():
                # проверка существования клиента
                client_id = await conn.fetchval(
                    "SELECT id FROM users WHERE tg_id = $1",
                    tg_id
                )
                
                '''
                # если клиента не существует - добавляем его в бд
                if not client_id:
                    client_id = await conn.fetchval(
                        "INSERT INTO clients (tg_id) VALUES ($1) RETURNING id",
                        tg_id
                    )
                '''
                
                # обновляем имя, если контакт с таким телефоном уже существует, иначе добавляем новый контакт
                contact_id = await conn.fetchval(
                    """ INSERT INTO client_contacts (client_id, name, phone)
                        VALUES ($1, $2, $3)
                        ON CONFLICT (client_id, phone) DO UPDATE
                        SET name = EXCLUDED.name
                        RETURNING id""",
                    client_id, name, normalized_phone
                )
            return contact_id

    async def create_repair_order(self, contact_id: int, data: dict):
        async with self.pool.acquire() as conn:
            order_number = await self.generate_order_number(conn)
            
            return await conn.fetchval(
                """INSERT INTO repair_orders 
                (contact_id, brand_id, device_type_id, model, problem, status_code, media_ids, order_number) 
                VALUES ($1, $2, $3, $4, $5, 'new', $6, $7)
                RETURNING id""",
                contact_id,
                data['brand_id'],
                data['device_type_id'],
                data['model'],
                data['problem'],
                data.get('media_ids', []),
                order_number
            )
            
    async def get_or_create_device_type(self, type_name: str):
        async with self.pool.acquire() as conn:
            # попытка найти существующий тип
            type_id = await conn.fetchval(
                "SELECT id FROM device_types WHERE name = $1",
                type_name.capitalize() # все типы с заглавной буквы
            )
            
            # если тип не найден - создаётся новый
            if not type_id:
                type_id = await conn.fetchval(
                    "INSERT INTO device_types (name) VALUES ($1) RETURNING id",
                    type_name.capitalize()
                )
                
            return type_id
                      
    async def get_or_create_brand(self, name: str, type_id: int):
        async with self.pool.acquire() as conn:
            # поиск или создание бренда с использованием нормализованного имени (с заглавной буквы)
            brand_id = await conn.fetchval(
                """INSERT INTO device_brands (name) 
                VALUES ($1) 
                ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name
                RETURNING id""",
                name.capitalize()
            )
            
            # создание связи бренда с типом устройства (игнорируется если уже есть)
            await conn.execute(
                """INSERT INTO device_type_brands (type_id, brand_id) 
                VALUES ($1, $2) 
                ON CONFLICT (type_id, brand_id) DO NOTHING""",
                type_id, brand_id
            )
            
            return brand_id

    async def generate_order_number(self, conn):
        # генерация вида Z-0101-1
        day_month = datetime.now().strftime('%m%d') # текущий день и месяц (0101 для 1 января)
        
        # считывание заказов с таким же днём и месяцем В ЛЮБОМ году
        daily_count = await conn.fetchval(
            """SELECT COUNT(*) 
            FROM repair_orders 
            WHERE EXTRACT(MONTH FROM created_at) = EXTRACT(MONTH FROM CURRENT_DATE)
            AND EXTRACT(DAY FROM created_at) = EXTRACT(DAY FROM CURRENT_DATE)
        """)
        
        return f'Z-{day_month}-{daily_count + 1}'
    
    @staticmethod
    def normalize_phone(phone: str):
        # удаление всех нецифровых символов
        digits = re.sub(r'[^\d]', '', phone)
        
        # 8 в начале номера меняется на 7
        if digits.startswith('8'):
            digits = '7' + digits[1:]
        # если номер записан без начальной цифры (8 или 7), в начало добавляется 7
        elif digits.startswith('9') and len(digits) == 10:
            digits = '7' + digits
            
        # добавления +, если его нет
        if not digits.startswith('+'):
            digits = f'+{digits}'
            
        # проверка длины (минимум 11 цифр с кодом страны)
        if len(digits) < 12: # +7 + 10 цифр
            raise ValueError('Номер телефона слишком короткий')
            
        return digits
    
    async def get_active_orders_by_phone(self, phone: str):
        # возврат всех незавершённых заказов по телефону
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """SELECT ro.*, rs.description, db.name as brand, dt.name as device_type, cc.name as client_name, cc.phone as client_phone
                FROM repair_orders ro
                JOIN client_contacts cc ON ro.contact_id = cc.id
                JOIN repair_statuses rs ON ro.status_code = rs.code
                JOIN device_brands db ON ro.brand_id = db.id
                JOIN device_types dt ON ro.device_type_id = dt.id
                WHERE cc.phone = $1 
                AND ro.completed_at IS NULL
                ORDER BY ro.created_at DESC""",
                phone
            )

    async def get_order_by_number(self, order_number: str):
        # возврат заказа по номеру заявки
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """SELECT ro.*, rs.description as status, db.name as brand, dt.name as device_type, cc.name as client_name, cc.phone as client_phone
                FROM repair_orders ro
                JOIN repair_statuses rs ON ro.status_code = rs.code
                JOIN device_brands db ON ro.brand_id = db.id
                JOIN device_types dt ON ro.device_type_id = dt.id
                JOIN client_contacts cc ON ro.contact_id = cc.id
                WHERE ro.order_number = $1""",
                order_number
            )
            
    async def get_orders_history_by_phone(self, phone: str):
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """SELECT
                    ro.id,
                    ro.order_number,
                    ro.created_at,
                    ro.completed_at,
                    dt.name as device_type,
                    db.name as brand,
                    ro.model,
                    rs.code as status_code,
                    ro.problem,
                    cc.name as client_name,
                    cc.phone as client_phone,
                    rs.description as status,
                    ro.media_ids
                FROM repair_orders ro
                JOIN client_contacts cc ON ro.contact_id = cc.id
                JOIN device_types dt ON ro.device_type_id = dt.id
                JOIN device_brands db ON ro.brand_id = db.id
                JOIN repair_statuses rs ON ro.status_code = rs.code
                WHERE cc.phone = $1
                ORDER BY ro.created_at DESC""",
                phone
            )
            
    async def get_orders_by_statuses(self, status_codes: list):
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                '''SELECT 
                    o.*, 
                    cc.name as client_name, 
                    cc.phone as client_phone, 
                    dt.name as device_type, 
                    db.name as brand, 
                    rs.description as status,
                    o.completed_at
                FROM repair_orders o
                JOIN client_contacts cc ON o.contact_id = cc.id
                JOIN device_types dt ON o.device_type_id = dt.id
                JOIN device_brands db ON o.brand_id = db.id
                JOIN repair_statuses rs ON o.status_code = rs.code
                WHERE o.status_code = ANY($1::text[])
                ORDER BY o.created_at DESC''',
                status_codes
            )
            
    async def get_order_by_id(self, order_id: int):
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                '''SELECT 
                    o.*, 
                    cc.name as client_name, 
                    cc.phone as client_phone, 
                    u.tg_id as client_id,
                    dt.name as device_type,
                    db.name as brand,
                    rs.description as status,
                    o.completed_at
                FROM repair_orders o
                JOIN client_contacts cc ON o.contact_id = cc.id
                JOIN users u ON u.id = cc.client_id
                JOIN device_types dt ON o.device_type_id = dt.id
                JOIN device_brands db ON o.brand_id = db.id
                JOIN repair_statuses rs ON o.status_code = rs.code
                WHERE o.id = $1''',
                order_id
            )
            
    async def update_order_status(self, order_id: int, new_status: str):
        async with self.pool.acquire() as conn:
            completion_statuses = {'issued', 'failure'}
            
            # для статусов 'issued' и 'failure' устанавливается completed_at
            if new_status in completion_statuses:
                await conn.execute(
                    '''UPDATE repair_orders
                    SET status_code = $1,
                        completed_at = CURRENT_TIMESTAMP
                    WHERE id = $2''',
                    new_status, order_id
                )
            else:
                await conn.execute(
                    'UPDATE repair_orders SET status_code = $1 WHERE id = $2',
                    new_status, order_id
                )

    async def delete_order(self, order_id: int):
        async with self.pool.acquire() as conn:
            await conn.execute(
                'DELETE FROM repair_orders WHERE id = $1',
                order_id
            )
            
    async def get_order_number(self, order_id: int):
        # получение номера заявки по id
        async with self.pool.acquire() as conn:
            return await conn.fetchval(
                "SELECT order_number FROM repair_orders WHERE id = $1",
                order_id
            )
            
    async def save_rating(self, order_id: int, rating: int):
        async with self.pool.acquire() as conn:
            await conn.execute(
                'UPDATE repair_orders SET rating = $1 WHERE id = $2',
                rating, order_id
            )
            
    async def save_feedback(self, order_id: int, feedback_text: str, media_ids: list = None):
        async with self.pool.acquire() as conn:
            await conn.execute(
                'UPDATE repair_orders SET feedback = $1, feedback_media = $2 WHERE id = $3',
                feedback_text, media_ids or [], order_id
            )
            
    async def get_stats(self, period: str):
        # получение статистики за период
        query = '''
            SELECT 
                COUNT(*) as count,
                AVG(EXTRACT(EPOCH FROM (completed_at - created_at))/86400) as avg_days,
                AVG(NULLIF(rating, 0)) as avg_rating
            FROM repair_orders
            WHERE completed_at IS NOT NULL
        '''
        
        if period == 'day':
            query += ' AND completed_at >= CURRENT_DATE' # только заявки, завершённые сегодня
        elif period == 'week':
            query += " AND completed_at >= (CURRENT_DATE - INTERVAL '7 days')"
        elif period == 'month':
            query += " AND completed_at >= (CURRENT_DATE - INTERVAL '30 days')"
            
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(query)
        
    async def add_admin(self, tg_id: int, username: str = None):
        async with self.pool.acquire() as conn:
            await conn.execute(
                """INSERT INTO admins (admin_id, username)
                SELECT id, $2 FROM users WHERE tg_id = $1
                ON CONFLICT (admin_id) DO UPDATE
                SET username = EXCLUDED.username""",
                tg_id, username
            )

    async def remove_admin(self, tg_id: int):
        async with self.pool.acquire() as conn:
            await conn.execute(
                """DELETE FROM admins 
                WHERE admin_id = (SELECT id FROM users WHERE tg_id = $1)""",
                tg_id
            )

    async def get_admins(self):
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                """SELECT u.tg_id as admin_id, a.username as username 
                FROM admins a
                JOIN users u ON a.admin_id = u.id
                ORDER BY u.tg_id"""
            )

    async def is_admin(self, tg_id: int):
        async with self.pool.acquire() as conn:
            return await conn.fetchval(
                """SELECT 1 FROM admins 
                WHERE admin_id = (SELECT id FROM users WHERE tg_id = $1)""",
                tg_id
            )
            
    async def get_admin_info(self, tg_id: int):
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                """SELECT u.tg_id as admin_id, a.username as username 
                FROM admins a
                JOIN users u ON a.admin_id = u.id
                WHERE u.tg_id = $1""",
                tg_id
            )
            
    async def get_all_users(self):
        # получение всех пользователей из users
        async with self.pool.acquire() as conn:
            return await conn.fetch(
                "SELECT tg_id FROM users"
            )
            
    async def add_user_if_not_exists(self, tg_id: int):
        # добавление пользователя в таблицу users, если его ещё нет
        async with self.pool.acquire() as conn:
            await conn.execute(
                """INSERT INTO users (tg_id)
                VALUES ($1)
                ON CONFLICT (tg_id) DO NOTHING""",
                tg_id
            )

    async def user_exists(self, tg_id: int):
        # проверка, существует ли пользователь в таблице users
        async with self.pool.acquire() as conn:
            return await conn.fetchval(
                "SELECT 1 FROM users WHERE tg_id = $1",
                tg_id
            )
            
    async def update_admin_username(self, tg_id: int, username: str):
        async with self.pool.acquire() as conn:
            await conn.execute(
                """UPDATE admins 
                SET username = $1 
                WHERE admin_id = (SELECT id FROM users WHERE tg_id = $2)""",
                username, 
                tg_id
            )
            
    async def save_client_question(self, user_id: int, question_text: str, media_ids: list = None):
        async with self.pool.acquire() as conn:
            return await conn.fetchval(
                """INSERT INTO client_questions 
                (user_id, question_text, media_ids) 
                VALUES ($1, $2, $3)
                RETURNING id""",
                user_id, question_text, media_ids or []
            )

    async def get_question_by_id(self, question_id: int):
        async with self.pool.acquire() as conn:
            return await conn.fetchrow(
                "SELECT * FROM client_questions WHERE id = $1",
                question_id
            )
            
    async def get_client_id_by_order_id(self, order_id: int):
        """получение tg_id клиента по ID заявки"""
        async with self.pool.acquire() as conn:
            result = await conn.fetchval(
                """SELECT u.tg_id 
                FROM repair_orders o
                JOIN client_contacts cc ON o.contact_id = cc.id
                JOIN users u ON cc.client_id = u.id
                WHERE o.id = $1""",
                order_id
            )
            return result

# глобальный экземпляр БД
db = Database()
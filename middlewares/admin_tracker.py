# middlewares/admin_tracker.py 



from aiogram import types
from typing import Callable, Dict, Any, Awaitable
from database import db




class AdminTrackerMiddleware:
    async def __call__(self, handler: Callable[[types.Message, Dict[str, Any]], Awaitable[Any]], event: types.Message, data: Dict[str, Any]):
        # проверка, является ли пользователь админом
        if await db.is_admin(event.from_user.id):
            # получение текущего username из БД
            admin_info = await db.get_admin_info(event.from_user.id)
            current_username = admin_info['username'] if admin_info else None



            
            # если username изменился или его не было - обновление
            new_username = event.from_user.username
            if new_username and new_username != current_username:
                await db.update_admin_username(event.from_user.id, new_username)



        
        return await handler(event, data)
# handlers/admin/orders_list_search.py

from aiogram import Router 
from .orders import order_actions, order_media, order_replies, order_search, orders_list

router = Router()

# подключение всех подроутеров
order_search.router.include_router(order_actions.router)
order_search.router.include_router(order_replies.router)
order_search.router.include_router(order_media.router)

# основные роутеры
router.include_router(orders_list.router)
router.include_router(order_search.router)
# states/admin/orders.py

from aiogram.fsm.state import State, StatesGroup

class OrdersStates(StatesGroup):
    VIEWING_ORDERS = State()
    REPLY_FROM_SEARCH = State() # ответ из поиска
    REPLY_FROM_LIST = State() # ответ из списка заявок
    WAITING_FOR_FEEDBACK = State()
    SEARCH_ORDER = State() # состояние для поиска
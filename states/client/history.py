# states/client/history.py
# состояния для истории заявок

from aiogram.fsm.state import State, StatesGroup

class HistoryState(StatesGroup):
    ENTER_PHONE = State()
# states/admin/stats.py

from aiogram.fsm.state import State, StatesGroup

class StatsStates(StatesGroup):
    VIEWING_STATS = State()  # состояние просмотра статистики
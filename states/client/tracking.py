# states/client/tracking.py
# состояния для отслеживания статуса ремонта

from aiogram.fsm.state import State, StatesGroup

class TrackingOrder(StatesGroup):
    TRACKING_ORDER = State()
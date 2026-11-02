# states/client/repair.py
# состояния для ремонта

from aiogram.fsm.state import State, StatesGroup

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
    EDIT_MENU = State()
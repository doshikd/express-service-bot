# states/admin/management.py

from aiogram.fsm.state import State, StatesGroup

class AddAdminState(StatesGroup):
    waiting_for_admin_id = State()
    
class RemoveAdminState(StatesGroup):
    waiting_for_admin_id = State()
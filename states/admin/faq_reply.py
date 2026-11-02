# states/admin/faq_reply.py

from aiogram.fsm.state import State, StatesGroup

class FAQReplyState(StatesGroup):
    WAITING_FOR_REPLY = State()
# states/client/faq.py
# состояния для вопросов

from aiogram.fsm.state import State, StatesGroup

class FAQStates(StatesGroup):
    IN_FAQ_MENU = State() 
    ASK_QUESTION = State()
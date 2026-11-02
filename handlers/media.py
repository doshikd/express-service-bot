# handlers/media.py
# обработчики для медиа

from aiogram import Router, F
from aiogram.types import Message, ContentType
from aiogram.fsm.context import FSMContext 
from texts import ERRORS_MEDIA

router = Router()

@router.message(F.content_type.in_({
    ContentType.PHOTO,
    ContentType.VIDEO,
    ContentType.VOICE,
    ContentType.DOCUMENT,
    ContentType.STICKER,
    ContentType.AUDIO,
    ContentType.VIDEO_NOTE
}))
async def handle_unexpected_media(message: Message, state: FSMContext):
    # на всякий случай проверка текущего состояния
    current_state = await state.get_state()

    # список состояний, где медиа разрешены
    media_allowed_states = {
        'RepairOrder.ADD_MEDIA',
        'FAQStates.ASK_QUESTION',
        'OrdersStates.REPLY_FROM_SEARCH',
        'OrdersStates.REPLY_FROM_LIST',
        'OrdersStates.WAITING_FOR_FEEDBACK',
        'FAQReplyState.WAITING_FOR_REPLY'
    }

    if current_state not in media_allowed_states:
        await message.answer(text=ERRORS_MEDIA, parse_mode='HTML')
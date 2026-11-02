# utils/album_buffer.py
# буферизация альбома

from typing import List
from aiogram.types import Message
import asyncio

_album_storage = {}
_album_locks = {}

async def add_to_album_buffer(media_group_id: str, message: Message):
    if media_group_id not in _album_storage:
        _album_storage[media_group_id] = []
        _album_locks[media_group_id] = asyncio.Event()
        
        # планирование сработки через 2.0 секунды
        async def flush():
            await asyncio.sleep(2.0)
            _album_locks[media_group_id].set()
            
        asyncio.create_task(flush())

    _album_storage[media_group_id].append(message)

    # ожидание, пока альбом соберётся
    await _album_locks[media_group_id].wait()
    
    # всегда возврат списка, даже пустого
    return _album_storage.pop(media_group_id, []) 

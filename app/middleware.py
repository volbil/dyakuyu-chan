from aiogram.types import TelegramObject
from app.database import sessionmanager
from app.service import log_message
from aiogram import BaseMiddleware


class SessionMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: TelegramObject, data: dict):
        async with sessionmanager.session() as session:
            data["session"] = session
            return await handler(event, data)


class LogMiddleware(BaseMiddleware):
    async def __call__(self, handler, event: TelegramObject, data: dict):
        async with sessionmanager.session() as session:
            await log_message(session, event.model_dump())
            return await handler(event, data)

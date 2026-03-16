from app.middleware import SessionMiddleware
from app.sync import process_summarizations
from app.middleware import LogMiddleware
from app.database import sessionmanager
from aiogram import Dispatcher
import asyncio
import logging

from app.utils import (
    get_settings,
    get_bot,
)


logging.basicConfig(level=logging.INFO)


async def main():
    logging.info("Starting bot...")

    settings = get_settings()
    sessionmanager.init(settings["database"]["endpoint"])

    asyncio.create_task(process_summarizations())

    from app.summarize import router as summarize_router

    bot = get_bot()

    dispatcher = Dispatcher()

    dispatcher.update.outer_middleware(SessionMiddleware())
    dispatcher.message.outer_middleware(LogMiddleware())

    dispatcher.include_router(summarize_router)

    await bot.delete_webhook(drop_pending_updates=False)
    await dispatcher.start_polling(bot)
    await sessionmanager.close()


if __name__ == "__main__":
    asyncio.run(main())

from aiogram.utils.chat_action import ChatActionSender
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import sessionmanager
from app.models import Summarization
from app.llm import generate_answer
from sqlalchemy import select
from app import constants
import asyncio
import logging
import time

from app.utils import (
    get_bot,
    utcnow,
)


async def run_summarizations(bot, session: AsyncSession):
    summarization = await session.scalar(
        select(Summarization)
        .filter(Summarization.status == constants.STATUS_PENDING)
        .order_by(Summarization.created.asc())
    )

    if not summarization:
        await asyncio.sleep(1)
        return

    async with ChatActionSender.typing(
        chat_id=summarization.chat_id,
        message_thread_id=summarization.thread_id,
        bot=bot,
    ):
        start = time.perf_counter()

        try:
            summarization.answer = await generate_answer(
                summarization.original_text,
                summarization.system_prompt,
                summarization.answer_model,
            )

            reply_message = await bot.send_message(
                chat_id=summarization.chat_id,
                reply_to_message_id=summarization.message_id,
                # NOTE: ugly hack, remove me
                message_thread_id=summarization.thread_id
                if summarization.thread_id != 1
                else None,
                text=summarization.answer,
            )

            summarization.status = constants.STATUS_SUCESS
            summarization.reply_message_id = reply_message.message_id

        except Exception as e:
            logging.error(f"Error generating response: {e}")
            summarization.status = constants.STATUS_FAIL

    summarization.answer_time = time.perf_counter() - start
    summarization.updated = utcnow()

    await session.commit()

    print(f"Processed summarization {summarization.reference}")


async def process_summarizations():
    bot = get_bot()

    async with sessionmanager.session() as session:
        while True:
            await run_summarizations(bot, session)

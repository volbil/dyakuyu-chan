from app.utils import round_datetime, get_settings, utcnow
from aiogram.filters import Command, CommandObject
from sqlalchemy.ext.asyncio import AsyncSession
from app.service import create_summarization
from app.service import count_summarizations
from aiogram.types import Message
from app.service import get_chat
from aiogram import Router


HIKKA_CHAT_ID = -1002142457586
PROG_CHAT_ID = -1001400012693
CAKE_CHAT_ID = -1001682122533
router = Router()


@router.message(Command("summarize", "beta", "emoji"))
async def summarize_command(
    message: Message,
    command: CommandObject,
    session: AsyncSession,
    bot: "Bot",
):
    MIN_LIMIT = 5
    MAX_LIMIT = 500
    DEFAULT_LIMIT = 50

    try:
        limit_count = int(command.args.split()[0])
        limit_count = max(MIN_LIMIT, min(limit_count, MAX_LIMIT))
    except Exception:
        limit_count = DEFAULT_LIMIT

    if message.chat.id not in [
        HIKKA_CHAT_ID,
        PROG_CHAT_ID,
        CAKE_CHAT_ID,
    ]:
        return

    now = utcnow()
    settings = get_settings()

    count_10m = await count_summarizations(
        session, round_datetime(now, minutes=10), message.from_user.id
    )

    count_1h = await count_summarizations(
        session, round_datetime(now), message.from_user.id
    )

    if (
        count_10m > settings["ratelimit"]["limit_10m"]
        or count_1h > settings["ratelimit"]["limit_1h"]
    ):
        await message.reply("Та відчепись ти")
        return

    thread_id = message.message_thread_id
    if message.chat.is_forum and thread_id is None:
        thread_id = 1

    message.message_id
    message.from_user.id
    message.chat.id

    await create_summarization(
        session,
        message.message_id,
        message.from_user.id,
        message.chat.id,
        thread_id,
        limit=limit_count,
        command_name=command.command,
    )

from app.models import MessageLog, Summarization, Chat
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app import constants

from app.utils import (
    get_settings,
    process_logs,
    get_prompt,
    utcnow,
)


async def log_message(session: AsyncSession, data: dict):
    try:
        message_thread_id = data["message_thread_id"]
        message_id = data["message_id"]
        chat_id = data["chat"]["id"]
        user_id = None

        try:
            user_id = data["from_user"]["id"]
        except Exception:
            pass

        now = utcnow()

        log = MessageLog(
            **{
                "message_thread_id": message_thread_id,
                "message_id": message_id,
                "user_id": user_id,
                "chat_id": chat_id,
                "created": now,
                "data": data,
            }
        )

        session.add(log)

        await session.commit()
    except Exception:
        print(data)


async def create_summarization(
    session: AsyncSession,
    message_id,
    user_id,
    chat_id,
    thread_id=None,
    limit=250,
    command_name=None,
):
    print(f"Limit: {limit}")

    settings = get_settings()
    now = utcnow()

    query_thread_id = None if thread_id == 1 else thread_id
    messages = await session.scalars(
        select(MessageLog)
        .filter(
            # NOTE: ugly hack, remove me
            MessageLog.message_thread_id == query_thread_id,
            MessageLog.chat_id == chat_id,
        )
        .order_by(MessageLog.created.desc())
        .limit(limit * 2)
    )

    result = process_logs(messages, limit)

    # prompt = "Напиши підсумок цих повідомлень: \n\n" + "\n".join(result)
    prompt_name = {
        "summarize": "harsh_summary.txt",
        "beta": "beta_summary.txt",
        "emoji": "emoji_summary.txt",
    }.get(command_name, "summarize")

    summarization = Summarization(
        **{
            # "system_prompt": get_prompt("prompt.txt"),
            "original_text": "\n".join(result),
            "system_prompt": get_prompt(prompt_name),
            "answer_model": settings["llm"]["model"],
            "status": constants.STATUS_PENDING,
            "message_id": message_id,
            "thread_id": thread_id,
            "user_id": user_id,
            "chat_id": chat_id,
            "created": now,
            "updated": now,
        }
    )

    session.add(summarization)
    await session.commit()

    print(f"Added summarization for {len(result)} messages")


async def count_summarizations(session: AsyncSession, after, user_id):
    count = await session.scalar(
        select(
            func.count(Summarization.id).filter(
                Summarization.user_id == user_id,
                Summarization.created >= after,
            )
        )
    )

    return count or 0


async def count_queue(session: AsyncSession):
    count = await session.scalar(
        select(
            func.count(Summarization.id).filter(
                Summarization.status == constants.STATUS_PENDING
            )
        )
    )

    return count or 0


async def get_chat(session: AsyncSession, chat_id):
    return await session.scalar(select(Chat).filter(Chat.chat_id == chat_id))


async def mute_chat(session: AsyncSession, chat_id):
    now = utcnow()

    if not (chat := await get_chat(session, chat_id)):
        chat = Chat(
            **{
                "chat_id": chat_id,
                "created": now,
                "updated": now,
            }
        )
        session.add(chat)

    chat.muted = True
    chat.updated = now

    await session.commit()

    return chat


async def unmute_chat(session: AsyncSession, chat_id):
    now = utcnow()

    if not (chat := await get_chat(session, chat_id)):
        chat = Chat(
            **{
                "chat_id": chat_id,
                "created": now,
                "updated": now,
            }
        )
        session.add(chat)

    chat.muted = False
    chat.updated = now

    await session.commit()

    return chat

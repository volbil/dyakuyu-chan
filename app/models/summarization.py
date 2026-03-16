from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import Mapped
from sqlalchemy import BigInteger
from datetime import datetime
from .base import Base


class Summarization(Base):
    __tablename__ = "service_summarizations"

    reply_message_id: Mapped[int] = mapped_column(BigInteger, nullable=True)
    message_id: Mapped[int] = mapped_column(BigInteger, nullable=True)
    thread_id: Mapped[int] = mapped_column(BigInteger, nullable=True)
    chat_id: Mapped[int] = mapped_column(BigInteger, nullable=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=True)
    answer_time: Mapped[float] = mapped_column(nullable=True)
    system_prompt: Mapped[str] = mapped_column(nullable=True)
    answer_model: Mapped[str] = mapped_column(nullable=True)
    answer: Mapped[str] = mapped_column(nullable=True)
    original_text: Mapped[str]
    created: Mapped[datetime]
    updated: Mapped[datetime]
    status: Mapped[str]

from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import Mapped
from sqlalchemy import BigInteger
from datetime import datetime
from .base import Base


class MessageLog(Base):
    __tablename__ = "service_message_logs"

    message_thread_id: Mapped[int] = mapped_column(BigInteger, nullable=True)
    message_id: Mapped[int] = mapped_column(BigInteger, nullable=True)
    chat_id: Mapped[int] = mapped_column(BigInteger, nullable=True)
    user_id: Mapped[int] = mapped_column(BigInteger, nullable=True)
    data: Mapped[dict] = mapped_column(JSONB, default={})
    created: Mapped[datetime]

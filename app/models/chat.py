from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import Mapped
from sqlalchemy import BigInteger
from datetime import datetime
from .base import Base


class Chat(Base):
    __tablename__ = "service_chats"

    muted: Mapped[bool] = mapped_column(default=False)
    chat_id: Mapped[int] = mapped_column(BigInteger)
    created: Mapped[datetime]
    updated: Mapped[datetime]

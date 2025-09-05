from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from infrastructure.database.base import Base


class MessageRecord(Base):
    __tablename__ = "message_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String, index=True, nullable=False)
    chat_room_id = Column(String, index=True, nullable=False)
    user_name = Column(String, index=True, nullable=False)
    chat_text = Column(String, nullable=False)
    message_type = Column(String, nullable=False)  # "text", "image", "video", etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())

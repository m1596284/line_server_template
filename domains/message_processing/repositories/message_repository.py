from typing import Optional, List
from sqlalchemy.orm import Session
from ..models.message import MessageRecord
from ..schemas.message_schemas import MessageCreate

# 1. Data persistence
# 2. Database operations
# 3. Error handling


class MessageRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_message_record(self, message: MessageCreate) -> MessageRecord:
        """
        Create a new message record
        """
        db_message = MessageRecord(
            user_id=message.user_id,
            chat_room_id=message.chat_room_id,
            user_name=message.user_name,
            chat_text=message.chat_text,
            message_type=message.message_type,
        )
        self.db.add(db_message)
        self.db.commit()
        self.db.refresh(db_message)
        return db_message

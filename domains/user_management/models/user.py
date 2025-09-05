from sqlalchemy import Column, String, DateTime
from sqlalchemy.sql import func
from infrastructure.database.base import Base


class User(Base):
    __tablename__ = "users"

    user_id = Column(String, primary_key=True, index=True)
    user_name = Column(String, index=True, nullable=False)
    picture_url = Column(String, nullable=True)
    status_message = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

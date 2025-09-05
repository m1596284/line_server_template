from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from infrastructure.database.base import Base


class FunctionLog(Base):
    __tablename__ = "function_logs"

    message_record_id = Column(Integer, primary_key=True, index=True)
    function_name = Column(String, index=True, nullable=False)
    execution_result = Column(JSONB, nullable=False)
    success = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

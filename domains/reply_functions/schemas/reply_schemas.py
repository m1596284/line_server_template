from pydantic import BaseModel
from typing import Dict, Any
from linebot.models import SendMessage


class ReplyResult(BaseModel):
    type: str  # "reply", "push"
    message: SendMessage

    class Config:
        arbitrary_types_allowed = True

    def model_dump_safe(self) -> Dict[str, Any]:
        """Safe serialization method, handle objects that cannot be serialized"""
        return {"type": self.type, "message_type": type(self.message).__name__}

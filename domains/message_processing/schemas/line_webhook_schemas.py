from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any


class LineSource(BaseModel):
    type: str
    user_id: Optional[str] = Field(None, alias="userId")
    group_id: Optional[str] = Field(None, alias="groupId")
    room_id: Optional[str] = Field(None, alias="roomId")

    class Config:
        populate_by_name = True


class LineMessage(BaseModel):
    type: str  # "text", "image", "video", "audio", "file", "location", "sticker"
    id: str
    # quote_token: Optional[str]
    text: Optional[str] = None  # Text message content


class LineEvent(BaseModel):
    """LINE Event Schema"""

    type: str
    mode: Optional[str] = None
    timestamp: Optional[int] = None
    source: LineSource = None
    webhookEventId: Optional[str] = None
    deliveryContext: Optional[Dict[str, Any]] = None
    message: LineMessage = None
    replyToken: Optional[str] = None

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "LineEvent":
        """Create LineEvent object from dictionary"""
        return cls(
            type=data.get("type", "unknown"),
            mode=data.get("mode"),
            timestamp=data.get("timestamp"),
            source=data.get("source"),
            webhookEventId=data.get("webhookEventId"),
            deliveryContext=data.get("deliveryContext"),
            message=data.get("message"),
            replyToken=data.get("replyToken"),
        )

    class Config:
        extra = "ignore"
        arbitrary_types_allowed = True


class LineWebhookRequest(BaseModel):
    """LINE Webhook Request Schema - More flexible validation"""

    destination: str  # Bot ID
    events: List[dict]  # Event list - use dict to keep flexibility

    def get_line_events(self) -> List[LineEvent]:
        """Convert dictionary events to LineEvent object list"""
        return [LineEvent.from_dict(event_data) for event_data in self.events]

    class Config:
        # Allow extra fields, ignore unknown fields
        extra = "ignore"
        # Allow arbitrary types
        arbitrary_types_allowed = True

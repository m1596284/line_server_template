from pydantic import BaseModel


class MessageCreate(BaseModel):
    user_id: str
    chat_room_id: str
    user_name: str
    chat_text: str
    message_type: str


class MatchResult(BaseModel):
    function_name: str
    message_text: str
    sub_action: str = None
    matched_keyword: str = None
    remaining_text: str = None
    url: str = None

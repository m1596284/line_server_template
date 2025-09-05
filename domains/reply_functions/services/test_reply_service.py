from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from linebot.models import TextSendMessage
from typing import List
from domains.message_processing.schemas.message_schemas import MatchResult


class TestReplyService:
    """
    Test reply service - Domain Service
    Focus on test-related reply logic
    """

    def __init__(self):
        self.logger = AppLogger.create_logger("test_reply_service")

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        """
        Pure test reply logic
        """
        try:
            reply_message = "Test okay"

            return [ReplyResult(type="reply", message=TextSendMessage(text=reply_message))]

        except Exception as e:
            self.logger.error(f"function fail: {str(e)}")
            return

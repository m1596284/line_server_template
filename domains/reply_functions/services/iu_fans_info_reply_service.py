from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from linebot.models import TextSendMessage
from typing import List
from domains.message_processing.schemas.message_schemas import MatchResult


class IUFansInfoReplyService:

    def __init__(self):
        self.logger = AppLogger.create_logger("iu_fans_info_reply_service")

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            url = "https://drive.google.com/file/d/0B7BRqa5AOBuHSlR1YWZiMVFONXM/view?usp=sharing"

            return [ReplyResult(type="reply", message=TextSendMessage(text=url))]

        except Exception as e:
            self.logger.error(f"function fail: {str(e)}")
            return

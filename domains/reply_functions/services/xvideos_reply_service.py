from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from linebot.models import VideoSendMessage
from typing import List
import requests
from domains.message_processing.schemas.message_schemas import MatchResult


class XvideosReplyService:

    def __init__(self):
        self.logger = AppLogger.create_logger("xvideos_reply_service")
        self.headers_postman = {"user-agent": "PostmanRuntime/7.24.1"}

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            r = requests.get(match_result.message_text, headers=self.headers_postman, timeout=10)
            video = r.text
            output_url = video[video.find("setVideoUrlHigh") + 17 : video.find("')", video.find("setVideoUrlHigh"))]
            picture_url = video[video.find("setThumbUrl169") + 16 : video.find("')", video.find("setThumbUrl169"))]
            return [
                ReplyResult(
                    type="reply",
                    message=VideoSendMessage(original_content_url=output_url, preview_image_url=picture_url),
                )
            ]

        except Exception as e:
            self.logger.error(f"function fail: {str(e)}")
            return

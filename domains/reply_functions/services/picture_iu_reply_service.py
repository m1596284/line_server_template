from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from linebot.models import ImageSendMessage
from typing import List
from domains.message_processing.schemas.message_schemas import MatchResult
from domains.reply_functions.repositories.picture_iu_repository import PictureIURepository
from random import randint


class PictureIUReplyService:

    def __init__(self, db):
        self.logger = AppLogger.create_logger("picture_iu_reply_service")
        self.picture_iu_repo = PictureIURepository(db)

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            table_size = self.picture_iu_repo.get_size_of_pictures()
            url_id = randint(0, table_size)
            picture_url = self.picture_iu_repo.get_picture_by_id(url_id).url
            preview_image_url = picture_url

            return [
                ReplyResult(
                    type="reply",
                    message=ImageSendMessage(original_content_url=picture_url, preview_image_url=preview_image_url),
                )
            ]

        except Exception as e:
            self.logger.error(f"function fail: {str(e)}")
            return None

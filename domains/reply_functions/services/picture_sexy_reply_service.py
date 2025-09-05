from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from linebot.models import FlexSendMessage, CarouselContainer
from typing import List
from domains.message_processing.schemas.message_schemas import MatchResult
from domains.reply_functions.repositories.picture_sexy_repository import PictureSexyRepository
from ..models.reply_model import PictureCosplayModel, PictureHotgirlModel, PictureForeignModel, PicturePornModel

from random import randint


class PictureSexyReplyService:

    def __init__(self, db):
        self.logger = AppLogger.create_logger("picture_sexy_reply_service")
        self.picture_sexy_repo = PictureSexyRepository(db)

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            if match_result.message_text == "cc":
                selected_model = PictureCosplayModel
            elif match_result.message_text == "mm":
                selected_model = PictureHotgirlModel
            elif match_result.message_text == "oo":
                selected_model = PictureForeignModel
            elif match_result.message_text == "pp":
                selected_model = PicturePornModel
            picture_container = self.picture_sexy_repo.get_all_pictures_by_model(selected_model)
            return [
                ReplyResult(
                    type="reply",
                    message=FlexSendMessage(
                        alt_text="Multiple pictures",
                        contents=picture_container,
                    ),
                )
            ]
        except Exception as e:
            self.logger.error(f"function fail: {str(e)}")
            return

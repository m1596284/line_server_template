from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from linebot.models import VideoSendMessage
from typing import List
import requests
from bs4 import BeautifulSoup
import random
from domains.message_processing.schemas.message_schemas import MatchResult


class PornReplyService:

    def __init__(self):
        self.logger = AppLogger.create_logger("porn_reply_service")
        self.headers_postman = {"user-agent": "PostmanRuntime/7.24.1"}

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            input_url = "https://www.xvideos.com/?k=" + match_result.remaining_text + "&sort=relevance&quality=hd"
            r = requests.get(input_url, headers=self.headers_postman, timeout=10)
            soup = BeautifulSoup(r.text, "html.parser")
            video_all = soup.find_all("div", class_="thumb")
            video = str(video_all[random.randint(1, 27)])
            input_url = "https://www.xvideos.com" + video[video.find("href") + 6 : video.find('">', 20)]
            r = requests.get(input_url, headers=self.headers_postman, timeout=10)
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

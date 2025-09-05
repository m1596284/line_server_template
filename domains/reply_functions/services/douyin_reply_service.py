from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from linebot.models import VideoSendMessage
from typing import List
import requests
from domains.message_processing.schemas.message_schemas import MatchResult


class DouyinReplyService:

    def __init__(self):
        self.logger = AppLogger.create_logger("douyin_reply_service")
        self.headers_hashtag = {"user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.93 Safari/537.36"}

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            message_text = match_result.message_text
            if message_text.find("v.douyin.com") != -1:
                input_url = message_text[message_text.find("http") : message_text.find("/", message_text.find("http") + 21) + 1]
                redirect_url = requests.get(input_url, headers=self.headers_hashtag, timeout=10).url
                item_ids = redirect_url[redirect_url.find("video") + 6 : redirect_url.find("?")]
            else:
                redirect_url = message_text[message_text.find("http") :]
                item_ids = redirect_url[redirect_url.find("video") + 6 : redirect_url.find("?")]
            api_url = f"https://douyin.wtf/api/hybrid/video_data?url=https://www.douyin.com/video/{item_ids}?previous_page=app_code_link&minimal=true"
            r = requests.get(api_url, headers=self.headers_hashtag, timeout=10)
            response_json = r.json()
            output_url = response_json.get("data", {}).get("video_data", {}).get("nwm_video_url")
            picture_url = response_json.get("data", {}).get("cover_data", {}).get("origin_cover", {}).get("url_list", [])[0]
            return [
                ReplyResult(
                    type="reply",
                    message=VideoSendMessage(original_content_url=output_url, preview_image_url=picture_url),
                )
            ]
        except Exception as e:
            self.logger.error(f"function fail: {str(e)}")
            return None

from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from linebot.models import VideoSendMessage
from typing import List
import requests
from domains.message_processing.schemas.message_schemas import MatchResult
from TikTokApi import TikTokApi
import asyncio
import os
from config.settings import Settings


class TiktokReplyService:

    def __init__(self):
        self.logger = AppLogger.create_logger("tiktok_reply_service")
        self.settings = Settings()
        self.ms_token = self.settings.ms_token
        self.headers_tiktok = (
            {
                "Connection": "keep-alive",
                "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/89.0.4389.128 Safari/537.36",
                "cookie": "tt_webid_v2=6959037401051137538; tt_webid=6959037401051137538; tt_csrf_token=j0TvYhLlP4wVH3kkPGE1SnJV; R6kq3TV7=AKd8C0B5AQAAlsnhC_dNThOO2LFlGoKpxjoFQo1jrmD30-pCQBfI0UfFMpd1|1|0|c51fda1def21369ba435be39ce1af5bc70653ee1",
            },
        )

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            self.logger.info(f"Processing TikTok reply for match result: {match_result}")
            async with TikTokApi() as api:
                await api.create_sessions(ms_tokens=[self.ms_token], num_sessions=1, sleep_after=3, browser=os.getenv("TIKTOK_BROWSER", "chromium"))
                video = api.video(url="https://www.tiktok.com/@davidteathercodes/video/7074717081563942186")
                print(f"video.as_dict: {video.info}")
                # video.bytes
                # async for related_video in video.related_videos(count=10):
                #     print(related_video)
                #     print(related_video.as_dict)

                # async for video in api.trending.videos(count=30):
                #     print(video)
                #     print(video.as_dict)

            # message_text = match_result.message_text
            # message_text = "https://vt.tiktok.com/ZSBnrwcUc/"
            # r = requests.get(message_text, headers=self.headers_tiktok, timeout=10)
            # r_text = r.text
            # video_url = r_text[r_text.find("playAddr") + 11 : r_text.find("downloadAddr") - 3]
            # video_url = video_url.encode("utf-8").decode("unicode_escape")
            # picture_url = r_text[r_text.find("originCover") + 14 : r_text.find("dynamicCover") - 3]
            # picture_url = picture_url.encode("utf-8").decode("unicode_escape")
            # headers_tiktok_referer = {"referer": f"{video_url}"}
            # self.logger.info(f"||| video_url: {video_url}")
            # self.logger.info(f"||| picture_url: {picture_url}")
            # self.logger.info(f"||| headers_tiktok_referer: {headers_tiktok_referer}")
            # return [
            #     ReplyResult(
            #         type="reply",
            #         message=VideoSendMessage(original_content_url=output_url, preview_image_url=picture_url),
            #     )
            # ]
        except Exception as e:
            self.logger.error(f"function fail: {str(e)}")
            return None

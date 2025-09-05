from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from linebot.models import TextSendMessage, ImageSendMessage
from typing import List
from domains.message_processing.schemas.message_schemas import MatchResult
import datetime


class WeatherReplyService:

    def __init__(self):
        self.logger = AppLogger.create_logger("test_reply_service")
        self.authorization = "CWB-7DBEB9CD-CC73-4483-8615-B05C5CE54979"
        self.headers = {"user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.93 Safari/537.36"}

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            weather_dict = {"雷達回波": "radar", "雷達": "radar", "radar": "radar", "衛星雲圖": "cloud", "雲圖": "cloud", "雨量": "rain", "紫外線": "UV", "溫度": "temperature", "氣溫": "temperature"}
            message_text = weather_dict.get(match_result.message_text.strip().lower(), "")

            if message_text == "radar":
                timestamp = datetime.datetime.now().timestamp() - 60 * 10
                date_time = datetime.datetime.fromtimestamp(timestamp)
                hour_now = date_time.strftime("%H")
                mins_now = date_time.strftime("%M")
                mins_now = f"{mins_now[:1]}0"
                today = date_time.strftime("%Y%m%d")
                today = f"{today}{hour_now}{mins_now}"
                url = f"https://www.cwa.gov.tw/Data/radar/CV1_3600_{today}.png"
            elif message_text == "cloud":
                timestamp = datetime.datetime.now().timestamp() - 60 * 30
                date_time = datetime.datetime.fromtimestamp(timestamp)
                hour_now = date_time.strftime("%H")
                mins_now = date_time.strftime("%M")
                mins_now = f"{mins_now[:1]}0"
                today = date_time.strftime("%Y-%m-%d")
                today = f"{today}-{hour_now}-{mins_now}"
                url = f"https://www.cwa.gov.tw/Data/satellite/TWI_VIS_TRGB_1375/TWI_VIS_TRGB_1375-{today}.jpg"
            elif message_text == "rain":
                timestamp = datetime.datetime.now().timestamp() - 60 * 20
                date_time = datetime.datetime.fromtimestamp(timestamp)
                hour_now = date_time.strftime("%H")
                mins_now = date_time.strftime("%M")
                mins_now = int(mins_now[:1])
                if mins_now > 3:
                    mins_now = 3
                else:
                    mins_now = 0
                mins_now = f"{mins_now}0"
                today = date_time.strftime("%Y-%m-%d")
                today = f"{today}_{hour_now}{mins_now}"
                url = f"https://www.cwa.gov.tw/Data/rainfall/{today}.QZT8.jpg"
            elif message_text == "UV":
                url = "https://www.cwa.gov.tw/Data/UVI/UVI.png"
            elif message_text == "temperature":
                timestamp = datetime.datetime.now().timestamp() - 60 * 30
                date_time = datetime.datetime.fromtimestamp(timestamp)
                hour_now = date_time.strftime("%H")
                mins_now = "00"
                today = date_time.strftime("%Y-%m-%d")
                today = f"{today}_{hour_now}{mins_now}"
                url = f"https://www.cwa.gov.tw/Data/temperature/{today}.GTP8.jpg"

            return [ReplyResult(type="reply", message=ImageSendMessage(original_content_url=url, preview_image_url=url))]
        except Exception as e:
            self.logger.error(f"function fail: {str(e)}")
            return
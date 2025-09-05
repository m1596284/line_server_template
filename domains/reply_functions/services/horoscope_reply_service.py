from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from linebot.models import TextSendMessage
from typing import List
from domains.message_processing.schemas.message_schemas import MatchResult
import requests
from bs4 import BeautifulSoup
import datetime

horoscope_dict = {"牡羊": 0, "金牛": 1, "雙子": 2, "巨蟹": 3, "獅子": 4, "處女": 5, "天秤": 6, "天蠍": 7, "射手": 8, "魔羯": 9, "摩羯": 9, "水瓶": 10, "雙魚": 11}


class HoroscopeReplyService:

    def __init__(self):
        self.logger = AppLogger.create_logger("horoscope_reply_service")
        self.headers = {"user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.93 Safari/537.36"}

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            today = datetime.datetime.today().strftime("%Y-%m-%d")
            message_text = match_result.message_text.strip()
            Main_page = f"https://astro.click108.com.tw/daily_{horoscope_dict[message_text]}.php?iAcDay={today}&iAstro={horoscope_dict[message_text]}"
            r = requests.get(Main_page, headers=self.headers)
            soup = BeautifulSoup(r.text, "html.parser")
            today_content = soup.find("div", class_="TODAY_CONTENT")
            msg = ""
            for thing in today_content:
                if str(type(thing)) != "<class 'bs4.element.NavigableString'>":
                    msg = f"{msg}{thing.text}\n"
            return [ReplyResult(type="reply", message=TextSendMessage(text=msg))]
        except Exception as e:
            self.logger.error(f"function fail: {str(e)}")
            return

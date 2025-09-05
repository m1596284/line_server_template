from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from linebot.models import TextSendMessage
from typing import List
from domains.message_processing.schemas.message_schemas import MatchResult
import requests
import json


class DictionaryReplyService:

    def __init__(self):
        self.logger = AppLogger.create_logger("Dictionary_reply_service")
        self.headers = {"user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.93 Safari/537.36"}

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            remaining_text = match_result.remaining_text.strip()
            main_url = f"https://api.urbandictionary.com/v0/define?term={remaining_text}"
            r = requests.get(main_url, headers=self.headers)
            json_dict = json.loads(r.text)
            output_str = f"Urban dictionary\n{remaining_text}\n\n"
            for num in range(len(json_dict["list"])):
                if num < 3:
                    temp_str = json_dict["list"][num]["definition"].replace("[", "").replace("]", "").replace("-", ": ").replace("\n", "")
                    output_str = f"{output_str}Def {num+1}: {temp_str}\n"
                    temp_str = json_dict["list"][num]["example"].replace("[", "").replace("]", "").replace("-", ": ").replace("\n", "")
                    output_str = f"{output_str}Ex {num+1}: {temp_str}\n\n"

            return [ReplyResult(type="reply", message=TextSendMessage(text=output_str))]

        except Exception as e:
            self.logger.error(f"funtion fail: {str(e)}")
            return

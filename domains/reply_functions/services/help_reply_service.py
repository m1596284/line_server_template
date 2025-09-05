from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from linebot.models import TextSendMessage
from typing import List
from domains.message_processing.schemas.message_schemas import MatchResult


class HelpReplyService:

    def __init__(self):
        self.logger = AppLogger.create_logger("help_reply_service")

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            reply_message = (
                "IU Line Bot v7.1 2025/07/25 " + "FastAPI mode" + "\n"
                "IU : 隨機IU" + "\n"
                "OO : 歐美" + "\n"
                "CC : Cosplay" + "\n"
                "MM : 台灣妹子" + "\n"
                "PP : 18禁" + "\n"
                "ex : line buy" + "\n" + "顯示回饋最高的10個網站" + "\n" + "\n"
                "ex : line buy 蝦皮" + "\n" + "顯示回饋網站的網站跟連結" + "\n" + "\n"
                "ex : 雙子, 巨蟹" + "\n" + "當日運勢短評" + "\n" + "\n"
                "ex : 來首 張震嶽" + "\n" + "ex:點播 105度的你" + "\n" + "會自動播出Youtube" + "\n\n"
                "ex : 字典 dinner" + "\n" + "提供Key的詞性解釋" + "\n\n"
                "ex : 許願 新增五月天圖庫" + "\n" + "將許願資訊匿名傳送給作者" + "\n\n"
                "ex : 雷達, 雲圖, 溫度, 紫外線, 雨量" + "\n" + "最近時間的天氣資訊" + "\n\n"
                "ex : 台北士林天氣" + "\n" + "高雄天氣" + "\n" + "地點的短期天氣預報" + "\n\n"
                "ex : 我就爛" + "\n" + "觸發關鍵字會自動展圖" + "\n" + "-h keyword 列出關鍵字表" + "\n\n"
                "自動展圖 : IG, youtube, Ptt(moPtt), 抖音, Twitter, imgur, #tag" + "\n"
                "Porn keyword ..."
            )

            return [ReplyResult(type="reply", message=TextSendMessage(text=reply_message))]

        except Exception as e:
            self.logger.error(f"function fail: {str(e)}")
            return None

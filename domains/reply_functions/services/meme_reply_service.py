from typing import List

from linebot.models import ImageSendMessage

from infrastructure.logger import AppLogger

from ..schemas.reply_schemas import ReplyResult
from domains.message_processing.schemas.message_schemas import MatchResult

meme_dict = {
    "等": "https://i.imgur.com/1tZ7Lky.jpg",
    "等等": "https://i.imgur.com/1tZ7Lky.jpg",
    "淫": "https://i.imgur.com/TAPyInv.gif",
    "笑": "https://i.imgur.com/TM6yjIP.jpg",
    "笑爆": "https://i.imgur.com/TM6yjIP.jpg",
    "怕爆": "https://i.imgur.com/575upT5.jpg",
    "浮": "https://i.imgur.com/Lb6DEfA.jpg",
    "福利": "https://i.imgur.com/Lb6DEfA.jpg",
    "浮力": "https://i.imgur.com/Lb6DEfA.jpg",
    "浮力熊": "https://i.imgur.com/Lb6DEfA.jpg",
    "福利熊": "https://i.imgur.com/Lb6DEfA.jpg",
    "香": "https://i.imgur.com/rATrykN.jpg",
    "真香": "https://i.imgur.com/rATrykN.jpg",
    "放": "https://i.imgur.com/ovTfWLH.jpg",
    "放開": "https://i.imgur.com/ovTfWLH.jpg",
    "放開我": "https://i.imgur.com/ovTfWLH.jpg",
    "安排": "https://i.imgur.com/aIChdNv.jpg",
    "排": "https://i.imgur.com/aIChdNv.jpg",
    "黑人問號": "https://i.imgur.com/TLkRaO1.jpg",
    "問號": "https://i.imgur.com/TLkRaO1.jpg",
    "??": "https://i.imgur.com/TLkRaO1.jpg",
    "？？": "https://i.imgur.com/TLkRaO1.jpg",
    "???": "https://i.imgur.com/TXn85ch.jpg",
    "ball?": "https://i.imgur.com/57PAADV.jpg?1",
    "？？？": "https://i.imgur.com/TXn85ch.jpg",
    "????": "https://i.imgur.com/6LgurSd.jpg",
    "？？？？": "https://i.imgur.com/6LgurSd.jpg",
    "MAGIC": "https://i.imgur.com/2TrIrTP.jpg",
    "去死": "https://i.imgur.com/usUrwW8.jpg",
    "森77": "https://i.imgur.com/Iz1nIvD.png",
    "森氣氣": "https://i.imgur.com/Iz1nIvD.png",
    "森七七": "https://i.imgur.com/Iz1nIvD.png",
    "ㄏ一ㄡ": "https://i.imgur.com/4MP8lyr.jpg",
    "ㄏㄧㄡ": "https://i.imgur.com/4MP8lyr.jpg",
    "诶": "https://i.imgur.com/aZyl8Bi.jpg",
    "我就爛": "https://i.imgur.com/Ruvwyij.jpg",
    "你也爛": "https://i.imgur.com/l0wHuRs.jpg",
    "一樣爛": "https://i.imgur.com/dk8xQld.jpg",
    "BADEGG": "https://i.imgur.com/QJneVFZ.gif",
    "OHOK": "https://i.imgur.com/D0ul0fD.gif",
    "我全都要": "https://i.imgur.com/hlJyTPN.png",
    "小孩才做選擇": "https://i.imgur.com/hlJyTPN.png",
    "小孩子才做選擇": "https://i.imgur.com/hlJyTPN.png",
    "危": "https://i.imgur.com/OClH4rO.jpg",
    "呵": "https://i.imgur.com/j3RU2tZ.jpg",
    "呵呵": "https://i.imgur.com/j3RU2tZ.jpg",
    "臉紅": "https://i.imgur.com/aiF3Ogu.jpg",
    "害羞": "https://i.imgur.com/aiF3Ogu.jpg",
    "我要": "https://i.imgur.com/m8szyWB.jpg",
    "期待": "https://i.imgur.com/m8szyWB.jpg",
    "想要": "https://i.imgur.com/m8szyWB.jpg",
    "揍": "https://i.imgur.com/GCr0cv3.jpg",
    "揍人": "https://i.imgur.com/GCr0cv3.jpg",
    "揍人喔": "https://i.imgur.com/GCr0cv3.jpg",
    "揍飛": "https://i.imgur.com/GCr0cv3.jpg",
    "一拳": "https://i.imgur.com/GCr0cv3.jpg",
    "欠打": "https://i.imgur.com/GCr0cv3.jpg",
    "欠揍": "https://i.imgur.com/GCr0cv3.jpg",
    "甚麼": "https://i.imgur.com/e1Oyx64.png",
    "什麼": "https://i.imgur.com/e1Oyx64.png",
    "蛤": "https://i.imgur.com/e1Oyx64.png",
    "這個": "https://i.imgur.com/OBqPm8w.png",
    "那個": "https://i.imgur.com/PJDVViX.png",
    "無辜": "https://i.imgur.com/C3UosqG.png",
    "大眼": "https://i.imgur.com/Xry6UDR.png",
    "就是你": "https://i.imgur.com/r0rhUvF.png",
    "怕": "https://i.imgur.com/pOnUfW9.png",
    "驚嚇": "https://i.imgur.com/pOnUfW9.png",
    "哪尼": "https://i.imgur.com/pOnUfW9.png",
    "就決定是你了": "https://i.imgur.com/r0rhUvF.png",
    "警察": "https://i.imgur.com/KiEDHuI.png",
    "警察_chu": "https://i.imgur.com/DM4rWta.png",
    "警察_kiki": "https://i.imgur.com/AwQv9az.png",
    "警察_ann": "https://i.imgur.com/oS4Rf51.png",
    "警察_pi": "https://i.imgur.com/FfDNbKg.png",
    "警察_shadow": "https://i.imgur.com/C09owev.png",
}


class MemeReplyService:

    def __init__(self):
        self.logger = AppLogger.create_logger("meme_reply_service")

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            meme_url = meme_dict.get(match_result.message_text.strip(), "No such Meme")

            return [
                ReplyResult(
                    type="reply",
                    message=ImageSendMessage(original_content_url=meme_url, preview_image_url=meme_url),
                )
            ]

        except Exception as e:
            self.logger.error(f"function fail: {str(e)}")
            return None

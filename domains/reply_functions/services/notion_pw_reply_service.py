from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from linebot.models import TextSendMessage
from typing import List
from domains.message_processing.schemas.message_schemas import MatchResult
from notion_client import Client
from config.settings import Settings


class NotionPWReplyService:

    def __init__(self):
        self.logger = AppLogger.create_logger("notion_pw_reply_service")

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            settings = Settings()
            notion_token = settings.notion_token
            notion_database_id = settings.notion_database_id
            search_keyword = match_result.remaining_text.strip().lower()
            notion = Client(auth=notion_token)
            results = notion.databases.query(
                notion_database_id,
                sorts=[{"property": "service", "direction": "ascending"}],
                filter={
                    "or": [
                        {"property": "service", "rich_text": {"contains": search_keyword}},
                        {"property": "tag", "multi_select": {"contains": search_keyword}},
                    ]
                },
            )
            reply_text = "Password Book\n\n"
            for result in results["results"]:
                properties = result.get("properties", {})
                service_data = properties.get("service", {}).get("title", [])
                service = service_data[0].get("plain_text", "") if service_data else ""

                account_data = properties.get("account", {}).get("rich_text", [])
                account = account_data[0].get("plain_text", "") if account_data else ""

                password_data = properties.get("password", {}).get("rich_text", [])
                password = password_data[0].get("plain_text", "") if password_data else ""

                link_data = properties.get("link", {}).get("rich_text", [])
                link = link_data[0].get("plain_text", "") if link_data else ""

                if service:
                    reply_text += f"{service}\n{account}\n{password}\n{link}\n\n"

            return [ReplyResult(type="reply", message=TextSendMessage(text=reply_text))]

        except Exception as e:
            self.logger.error(f"function fail: {str(e)}")
            return []

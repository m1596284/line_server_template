# 1. Python standard library
import traceback
from typing import List, Dict, Any, Optional

# 2. Third-party libraries
from linebot import LineBotApi
from sqlalchemy.orm import Session

# 3. Local application - Infrastructure and configuration
from config.settings import Settings
from infrastructure.logger import AppLogger

# 4. Local application - Same domain (relative imports)
from ..permissions import permissions
from ..repositories.function_log_repository import FunctionLogRepository
from ..repositories.message_repository import MessageRepository
from ..schemas.line_webhook_schemas import LineEvent, LineSource
from ..schemas.message_schemas import MessageCreate, MatchResult
from ..services.keyword_matcher_service import KeywordMatcherService
from ..services.message_processor_service import MessageProcessorService

# 5. Local application - Cross domain (absolute imports)
from domains.user_management.repositories.user_repository import UserRepository
from domains.user_management.schemas.user_schemas import UserCreate

# 6. Reply services (alphabetical order)
from domains.reply_functions.services.dictionary_reply_service import DictionaryReplyService
from domains.reply_functions.services.douyin_reply_service import DouyinReplyService
from domains.reply_functions.services.help_reply_service import HelpReplyService
from domains.reply_functions.services.horoscope_reply_service import HoroscopeReplyService
from domains.reply_functions.services.instagram_reply_service import InstagramReplyService
from domains.reply_functions.services.iu_fans_info_reply_service import IUFansInfoReplyService
from domains.reply_functions.services.meme_reply_service import MemeReplyService
from domains.reply_functions.services.notion_pw_reply_service import NotionPWReplyService
from domains.reply_functions.services.picture_iu_reply_service import PictureIUReplyService
from domains.reply_functions.services.picture_sexy_reply_service import PictureSexyReplyService
from domains.reply_functions.services.porn_reply_service import PornReplyService
from domains.reply_functions.services.test_reply_service import TestReplyService
from domains.reply_functions.services.weather_reply_service import WeatherReplyService
from domains.reply_functions.services.xvideos_reply_service import XvideosReplyService

settings = Settings()


class LineMessageApplicationService:
    """
    Application Service - Responsible for:
    1. Business process orchestration
    2. Coordinating multiple Domain Services
    3. Transaction management
    4. Processing log recording
    """

    def __init__(self, db: Session):
        self.db = db
        self.logger = AppLogger.create_logger("line_message_application_service")
        self.line_bot_api = LineBotApi(settings.line_channel_access_token)
        self.user_repository = UserRepository(db)
        self.message_repository = MessageRepository(db)
        self.function_log_repository = FunctionLogRepository(db)

        # Domain Services
        self.message_processor = MessageProcessorService()
        self.keyword_matcher = KeywordMatcherService()

        # Reply Services - Extended support for more services
        self.reply_services = {
            "test": TestReplyService(),
            # "weather": WeatherReplyService(),
            "help": HelpReplyService(),
            "meme": MemeReplyService(),
            "porn": PornReplyService(),
            "xvideos": XvideosReplyService(),
            "douyin": DouyinReplyService(),
            "instagram": InstagramReplyService(),
            "picture_iu": PictureIUReplyService(db),
            "picture_sexy": PictureSexyReplyService(db),
            "dictionary": DictionaryReplyService(),
            "weather": WeatherReplyService(),
            "iu_fans_info": IUFansInfoReplyService(),
            "horoscope": HoroscopeReplyService(),
            "notion_pw": NotionPWReplyService(),
            # "tiktok": TiktokReplyService(),
            # "search": SearchReplyService(),
            # "config": ConfigReplyService(),
            # "news": NewsReplyService(),
            # "music": MusicReplyService(),
            # "url_youtube": YoutubeUrlReplyService(),
            # "url_instagram": InstagramUrlReplyService(),
            # "url_general": GeneralUrlReplyService(),
            # "zodiac": ZodiacReplyService(),
        }
        self.restricted_services = permissions.RESTRICTED_SERVICES
        self.permission_checkers = {
            "iu_fans_info": self._check_iu_fans_permission,
            "notion_pw": self._check_pw_permission,
        }

        # Load configuration from permissions module
        self.iu_fans_club_members = permissions.IU_FANS_CLUB_MEMBERS
        self.iu_fans_club_chat_rooms = permissions.IU_FANS_CLUB_CHAT_ROOMS
        self.admin_id = permissions.ADMIN_ID

    async def process_line_events(self, events: List[LineEvent]) -> dict:
        """
        Complete workflow for processing LINE events
        This is the core responsibility of Application Service - orchestrating the entire business process
        """
        processed_count = 0
        failed_count = 0
        for event in events:
            try:
                self.logger.info(f"Processing event: {event}")
                if event.type == "unknown":
                    self.logger.warning(f"Unknown event type: {event.type}")
                    continue
                self.logger.info("Getting user profile")
                user_profile = await self._get_user_profile(event.source)
                self.logger.info(f"User profile: {user_profile}")
                self.user_repository.create_or_update(user_profile)
                self.logger.info("User profile updated or created")

                if event.type == "message" and event.message.type == "text":
                    self.logger.info(f"Processing text message: {event.message.text}")
                    await self._process_text_message(event, user_profile)
                    processed_count += 1
                else:
                    self.logger.info(f"Ignoring non-text message: {event.type}")

            except Exception as e:
                self.logger.error(f"Failed to process event: {str(e)}")
                self.logger.error(f"Error location:\n{traceback.format_exc()}")
                failed_count += 1

        return {"processed": processed_count, "failed": failed_count}

    async def _process_text_message(self, event: LineEvent, user_profile: UserCreate):
        """
        Complete workflow for processing text messages - supports new match result format
        """
        user_id = event.source.user_id
        chat_room_id = await self._get_chat_room_id(event.source)
        chat_type = event.source.type
        message_text = event.message.text
        reply_token = event.replyToken

        try:
            # 1. Record original message
            message = MessageCreate(user_id=user_id, chat_room_id=chat_room_id, user_name=user_profile.user_name, chat_text=message_text, message_type=event.message.type)
            message_record = self.message_repository.create_message_record(message)

            # 2. Keyword matching - using new match result
            match_result = self.keyword_matcher.match_keyword(message_text)

            if not match_result:
                self.logger.info(f"No matching keyword found: {message_text}")
                return

            # 3. Permission check - only check restricted services
            if match_result.function_name in self.permission_checkers:
                self.logger.info(f"Checking permission: user_id={user_id}, chat_room_id={chat_room_id}, function_name={match_result.function_name}")
                permission_checker = self.permission_checkers[match_result.function_name]
                permission_result = permission_checker(user_id, chat_room_id)

                if not permission_result:
                    self.logger.warning(f"Permission denied: user_id={user_id}, function={match_result.function_name}")
                    return

            # 3. Execute corresponding reply function - pass complete match result
            result_list = await self._execute_reply_function(
                match_result,
                chat_room_id,
                chat_type,
            )

            if not result_list:
                self.logger.info(f"No corresponding reply: {match_result.function_name} for {chat_type} {chat_room_id}")
                return

            # 4. Send reply
            for result in result_list:
                if result.type == "reply":
                    await self.message_processor.reply_message(reply_token, result.message)
                if result.type == "push":
                    await self.message_processor.push_message(chat_room_id, result.message)

            # 5. Record function execution result
            await self.function_log_repository.create_function_log(
                message_record_id=message_record.id,
                function_name=match_result.function_name,
                execution_result={
                    "results_count": len(result_list),
                    "results": [result.model_dump() for result in result_list],
                    "matched_keyword": match_result.matched_keyword,
                },
                success=True,
            )

            self.logger.info(f"Message processing completed: {match_result.function_name} for {chat_type} {chat_room_id}")

        except Exception as e:
            # Record processing failure
            await self.function_log_repository.create_function_log(
                message_record_id=message_record.id if 'message_record' in locals() else None,
                function_name=match_result.function_name if 'match_result' in locals() else "unknown",
                execution_result={"error": str(e)},
                success=False,
            )
            raise

    async def _get_chat_room_id(self, source: LineSource) -> str:
        """
        Get unified Chat Room ID from LINE Source
        """
        if source.type == "user":
            return source.user_id
        elif source.type == "group":
            return source.group_id
        elif source.type == "room":
            return source.room_id
        else:
            raise ValueError(f"Unknown source type: {source.type}")

    async def _get_user_profile(self, source: LineSource) -> UserCreate:
        if source.type == "user":
            user_profile = self.line_bot_api.get_profile(source.user_id)
        elif source.type == "group":
            user_profile = self.line_bot_api.get_group_member_profile(source.group_id, source.user_id)
        elif source.type == "room":
            user_profile = self.line_bot_api.get_room_member_profile(source.room_id, source.user_id)
        return UserCreate(user_id=user_profile.user_id, user_name=user_profile.display_name, picture_url=user_profile.picture_url, status_message=user_profile.status_message)

    async def _execute_reply_function(self, match_result: MatchResult, chat_room_id: str, chat_type: str = "user"):
        """
        Execute reply function - supports sub-actions and matched keyword parameters
        """
        self.logger.info(f"Executing reply function: {match_result.function_name}, matched keyword: {match_result.matched_keyword}")
        if match_result.function_name in self.reply_services:
            reply_service = self.reply_services[match_result.function_name]
            return await reply_service.generate_reply(match_result, chat_room_id, chat_type)
        else:
            self.logger.warning(f"No corresponding reply service found: {match_result.function_name}")
            return []

    def _check_iu_fans_permission(self, user_id: str, chat_room_id: str) -> bool:
        user_allowed = user_id in self.iu_fans_club_members
        chatroom_allowed = chat_room_id in self.iu_fans_club_chat_rooms

        return user_allowed and chatroom_allowed

    def _check_pw_permission(self, user_id: str, chat_room_id: str) -> bool:
        user_allowed = user_id == self.admin_id
        chatroom_allowed = chat_room_id == self.admin_id

        return user_allowed and chatroom_allowed

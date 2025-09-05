from linebot import LineBotApi
from linebot.models import SendMessage

from config.settings import Settings
from infrastructure.logger import AppLogger


class MessageProcessorService:
    """
    Message Processing Service - Domain Service
    Handles core logic related to LINE Bot
    """

    def __init__(self):
        self.settings = Settings()
        self.logger = AppLogger.create_logger("message_processor_service")
        self.line_bot_api = LineBotApi(self.settings.line_channel_access_token)

    async def reply_message(self, reply_token: str, message: SendMessage):
        """
        Send LINE reply message - Pure LINE Bot logic
        """
        try:
            self.line_bot_api.reply_message(reply_token, message)

            # Log different types of messages
            message_type = type(message).__name__
            self.logger.info(f"LINE reply sent successfully: {reply_token}, message type: {message_type}")

        except Exception as e:
            self.logger.error(f"LINE reply send failed: {str(e)}")
            raise

    async def push_message(self, chat_room: str, message: SendMessage):
        """
        Send LINE push message - Pure LINE Bot logic
        """
        try:
            self.line_bot_api.push_message(chat_room, message)

            # Log different types of messages
            message_type = type(message).__name__
            self.logger.info(f"LINE push sent successfully: {chat_room}, message type: {message_type}")

        except Exception as e:
            self.logger.error(f"LINE push send failed: {str(e)}")
            raise

    def validate_line_signature(self, body: str, signature: str) -> bool:
        """Validate LINE signature"""
        # Implement LINE signature verification logic
        pass

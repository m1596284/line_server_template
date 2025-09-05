import re
from typing import Dict, List, Optional, Tuple
from abc import ABC, abstractmethod
from infrastructure.logger import AppLogger
from ...reply_functions.services.meme_reply_service import meme_dict
from ...reply_functions.services.horoscope_reply_service import horoscope_dict
from ..schemas.message_schemas import MatchResult


class BaseMatcher(ABC):
    """Abstract matcher base class"""

    def __init__(self, logger: AppLogger):
        self.logger = logger
        self._next_matcher: Optional[BaseMatcher] = None

    def set_next(self, matcher: 'BaseMatcher') -> 'BaseMatcher':
        self._next_matcher = matcher
        return matcher

    def handle(self, message_text: str) -> Optional[MatchResult]:
        result = self._match(message_text)
        if result:
            return result
        elif self._next_matcher:
            return self._next_matcher.handle(message_text)
        return None

    @abstractmethod
    def _match(self, message_text: str) -> Optional[MatchResult]:
        pass


class ExactMatcher(BaseMatcher):
    """Exact matcher"""

    def __init__(self, logger: AppLogger, keyword_mappings: Dict[str, List[str]]):
        super().__init__(logger)
        self.keyword_mappings = keyword_mappings

    def _match(self, message_text: str) -> Optional[MatchResult]:
        message_lower = message_text.lower().strip()

        for function_name, keywords in self.keyword_mappings.items():
            for keyword in keywords:
                if keyword.lower() == message_lower:
                    return MatchResult(function_name=function_name, message_text=message_lower, matched_keyword=keyword)
        return None


class PrefixMatcher(BaseMatcher):

    def __init__(self, logger: AppLogger, prefix_mappings: Dict[str, List[str]]):
        super().__init__(logger)
        self.prefix_mappings = prefix_mappings

    def _match(self, message_text: str) -> Optional[MatchResult]:
        message_lower = message_text.lower().strip()

        for function_name, keywords in self.prefix_mappings.items():
            for keyword in keywords:
                if message_lower.startswith(keyword.lower()) and message_lower[len(keyword) : len(keyword) + 1] == " ":
                    return MatchResult(
                        function_name=function_name, message_text=message_text, matched_keyword=keyword, remaining_text=message_text[len(keyword) + 1 :]
                    )  # Pass complete original message
        return None


class UrlMatcher(BaseMatcher):

    def __init__(self, logger: AppLogger, url_patterns: Dict[str, str]):
        super().__init__(logger)
        self.url_patterns = url_patterns

    def _match(self, message_text: str) -> Optional[MatchResult]:

        # Directly check if the message contains URL patterns for specific platforms
        for function_name, pattern in self.url_patterns.items():
            if re.search(pattern, message_text.lower()):
                # Extract the actual URL
                extracted_url = self._extract_url(message_text)
                return MatchResult(function_name=function_name, message_text=message_text, matched_keyword=extracted_url or message_text, url=extracted_url or message_text)

        return None

    def _extract_url(self, text: str) -> Optional[str]:
        """Extract URL from text"""
        url_pattern = r'https?://[^\s]+'
        match = re.search(url_pattern, text)
        return match.group(0) if match else None

    # def _is_url(self, text: str) -> bool:
    #     url_pattern = r'https?://[^\s]+|www\.[^\s]+'
    #     return bool(re.search(url_pattern, text))


class KeywordMatcherService:
    """
    Keyword matching service - Domain Service
    Pure domain logic, no external resource dependencies
    """

    def __init__(self):
        self.logger = AppLogger.create_logger("keyword_matcher_service")
        self.keyword_mappings = {
            "test": ["test"],
            "help": ["幫助", "menu", "help", "說明", "指令", "功能"],
            "iu_fans_info": ["iu粉汁", "iu粉汁祕辛", "iu粉絲資訊", "iu粉絲祕辛"],
            "picture_sexy": ["cc", "mm", "oo", "pp"],
            "picture_iu": ["iu", "uu"],
            "weather": ["雷達回波", "雷達", "radar", "衛星雲圖", "雲圖", "雨量", "紫外線", "溫度", "氣溫"],
            "horoscope": list(horoscope_dict.keys()),
            "meme": list(meme_dict.keys()),
        }
        self.prefix_mappings = {
            "notion_pw": ["pw"],
            "porn": ["porn"],
            "dictionary": ["字典", "dictionary", "dict", "查"],
        }
        self.url_patterns = {
            'youtube': r'(youtube\.com|youtu\.be)',
            'instagram': r'instagram\.com',
            'twitter': r'(twitter\.com|x\.com)',
            'facebook': r'facebook\.com',
            'xvideos': r'xvideos\.com',
            "douyin": r'v.douyin\.com',
        }
        self.main_keywords = {"news": ["新聞", "news"], "music": ["音樂", "music"]}
        self.sub_keywords = {"taiwan": ["台灣", "taiwan", "tw"], "world": ["世界", "world", "global"], "play": ["播放", "play"], "search": ["搜尋", "search"]}

        # 建立責任鏈
        self._setup_matcher_chain()

    def _setup_matcher_chain(self):
        """Setup matcher chain"""
        exact_matcher = ExactMatcher(self.logger, self.keyword_mappings)
        prefix_matcher = PrefixMatcher(self.logger, self.prefix_mappings)
        url_matcher = UrlMatcher(self.logger, self.url_patterns)

        # Setup chain order - split writing for easy reading and adjustment
        exact_matcher.set_next(prefix_matcher).set_next(url_matcher)

        self.matcher_chain = exact_matcher

    def match_keyword(self, message_text: str) -> Optional[MatchResult]:
        """
        Match corresponding reply function based on message content
        Using chain of responsibility pattern to handle multiple matching scenarios
        """
        result = self.matcher_chain.handle(message_text)

        return result

    def add_keyword_mapping(self, function_name: str, keywords: List[str]):
        """Add new keyword mapping"""
        if function_name not in self.keyword_mappings:
            self.keyword_mappings[function_name] = []
        self.keyword_mappings[function_name].extend(keywords)

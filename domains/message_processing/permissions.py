"""
Permission and authorization configuration for message processing domain
Contains user permissions, access control rules, and authorization data
"""

from typing import Dict, Set


class MessageProcessingPermissions:
    """
    Permission configuration for message processing domain
    Contains authorization rules and access control data
    """

    # IU fans club members - User ID: User name
    IU_FANS_CLUB_MEMBERS: Dict[str, str] = {
        "U898b0be359442b95fabc587d6b9aed9e": "MarkChu",
        "Uedd40e569016423ab09cae64ffb6f30e": "小柏 Brian",
        "U4a1911de802e7b89eeb3f00c5708518a": "Ren",
        "U25ebe1674c8cf0b8d952826ba4939e5b": "企鵝",
        "U2c80f8a3dddcfa58ed8805cdfc7b5a39": "SONY FANG 弘毅",
        "U0c22eef0cb9f7020a64e80b8563abc11": "Mak",
        "U5ba72e141d432b2443c772eaf5daf3c0": "Line server",
    }

    # IU fans club chat rooms - Chat room ID: Chat room name
    IU_FANS_CLUB_CHAT_ROOMS: Dict[str, str] = {
        "C751440a6c38ad6d7e4ac80743e0e50ea": "IU fans club",
        "C1234567890abcdef1234567890abcdef": "MarkChu",
        "U5ba72e141d432b2443c772eaf5daf3c0": "Line server",
    }

    # Administrator ID
    ADMIN_ID: str = "U898b0be359442b95fabc587d6b9aed9e"

    # Restricted services that require special permissions
    RESTRICTED_SERVICES: Set[str] = {"iu_fans_info", "notion_pw"}


# Singleton instance
permissions = MessageProcessingPermissions()

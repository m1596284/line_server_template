from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class UserCreate(BaseModel):
    user_id: str
    user_name: str
    picture_url: Optional[str] = None
    status_message: Optional[str] = None


class UserUpdate(BaseModel):
    user_name: Optional[str] = None
    picture_url: Optional[str] = None
    status_message: Optional[str] = None


class UserResponse(BaseModel):
    user_id: str
    user_name: str
    picture_url: Optional[str] = None
    status_message: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

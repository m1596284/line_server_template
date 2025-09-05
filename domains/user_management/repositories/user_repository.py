from typing import Optional, List
from sqlalchemy.orm import Session
from domains.user_management.models.user import User
from ..schemas.user_schemas import UserCreate, UserUpdate
from infrastructure.logger import AppLogger

# 1. Data persistence
# 2. Database operations
# 3. Error handling


class UserRepository:
    def __init__(self, db: Session):
        self.db = db
        self.logger = AppLogger.create_logger("user_repository")

    def create(self, user_data: UserCreate) -> User:
        db_user = User(user_id=user_data.user_id, user_name=user_data.user_name, picture_url=user_data.picture_url, status_message=user_data.status_message)
        self.db.add(db_user)
        self.db.commit()
        self.db.refresh(db_user)
        return db_user

    def create_or_update(self, user_data: UserCreate) -> User:
        """
        Create or update user, if user already exists then update
        """
        db_user = self.get_by_user_id(user_data.user_id)
        if db_user:
            for field, value in user_data.model_dump(exclude_unset=True).items():
                setattr(db_user, field, value)
            self.db.commit()
            self.db.refresh(db_user)
        else:
            db_user = self.create(user_data)
        return db_user

    def get_by_user_id(self, user_id: str) -> Optional[User]:
        return self.db.query(User).filter(User.user_id == user_id).first()

    def get_by_user_name(self, user_name: str) -> Optional[User]:
        return self.db.query(User).filter(User.user_name == user_name).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        return self.db.query(User).offset(skip).limit(limit).all()

    def update(self, user_id: str, user_data: UserUpdate) -> Optional[User]:
        db_user = self.get_by_user_id(user_id)
        if db_user:
            for field, value in user_data.model_dump(exclude_unset=True).items():
                setattr(db_user, field, value)
            self.db.commit()
            self.db.refresh(db_user)
        return db_user

    def delete(self, user_id: str) -> bool:
        db_user = self.get_by_user_id(user_id)
        if db_user:
            self.db.delete(db_user)
            self.db.commit()
            return True
        return False

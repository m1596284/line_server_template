from typing import List
from sqlalchemy.orm import Session
from passlib.context import CryptContext
from infrastructure.logger import AppLogger
from ..repositories.user_repository import UserRepository
from ..schemas.user_schemas import UserCreate, UserUpdate, UserResponse
from ..models.user import User
from shared.exceptions import UserNotFoundException, UserAlreadyExistsException


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# 1. Business process orchestration
# 2. Cross-aggregate coordination
# 3. Transaction management
# 4. Call Domain Model


class UserService:
    def __init__(self, db: Session):
        self.user_repo = UserRepository(db)
        self.logger = AppLogger.create_logger("user_service")

    def create_user(self, user_data: UserCreate) -> UserResponse:

        # Check if user already exists
        if self.user_repo.get_by_user_id(user_data.user_id):
            raise UserAlreadyExistsException(user_data.user_id)

        # Create user
        db_user = self.user_repo.create(user_data)
        return UserResponse.model_validate(db_user)

    def get_user(self, user_id: int) -> UserResponse:
        db_user = self.user_repo.get_by_id(user_id)
        if not db_user:
            raise UserNotFoundException(user_id)
        return UserResponse.model_validate(db_user)

    def get_users(self, skip: int = 0, limit: int = 100) -> List[UserResponse]:
        users = self.user_repo.get_all(skip, limit)
        return [UserResponse.model_validate(user) for user in users]

    def update_user(self, user_id: int, user_data: UserUpdate) -> UserResponse:
        db_user = self.user_repo.update(user_id, user_data)
        if not db_user:
            raise UserNotFoundException(user_id)
        return UserResponse.model_validate(db_user)

    def delete_user(self, user_id: int) -> bool:
        if not self.user_repo.get_by_id(user_id):
            raise UserNotFoundException(user_id)
        result = self.user_repo.delete(user_id)
        return result

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return pwd_context.verify(plain_password, hashed_password)

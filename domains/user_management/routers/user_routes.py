from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from infrastructure.database import get_db
from ..schemas.user_schemas import UserCreate, UserUpdate, UserResponse
from ..services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])

# 1. Request validation (Pydantic handles automatically)
# 2. Call Application Service
# 3. Handle exceptions
# 4. Return response


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data: UserCreate, db: Session = Depends(get_db)):
    user_service = UserService(db)
    return user_service.create_user(user_data)


@router.get("/", response_model=List[UserResponse])
def get_users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    user_service = UserService(db)
    return user_service.get_users(skip, limit)


@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: str, db: Session = Depends(get_db)):
    user_service = UserService(db)
    return user_service.get_user(user_id)


@router.put("/{user_id}", response_model=UserResponse)
def update_user(user_id: str, user_data: UserUpdate, db: Session = Depends(get_db)):
    user_service = UserService(db)
    return user_service.update_user(user_id, user_data)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: str, db: Session = Depends(get_db)):
    user_service = UserService(db)
    user_service.delete_user(user_id)
    user_service = UserService(db)
    user_service.delete_user(user_id)

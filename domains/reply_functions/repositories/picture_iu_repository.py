from typing import Optional, List
from sqlalchemy.orm import Session
from ..models.reply_model import PictureIuModel
from infrastructure.logger import AppLogger


class PictureIURepository:
    def __init__(self, db: Session):
        self.db = db
        self.logger = AppLogger.create_logger("picture_iu_repository")

    def get_picture_by_id(self, picture_id: int) -> Optional[PictureIuModel]:
        try:
            picture = self.db.query(PictureIuModel).filter(PictureIuModel.id == picture_id).first()
            return picture
        except Exception as e:
            self.logger.error(f"Error fetching picture by id {picture_id}: {str(e)}")
            return None

    def get_all_pictures(self) -> List[PictureIuModel]:
        try:
            pictures = self.db.query(PictureIuModel).all()
            return pictures
        except Exception as e:
            self.logger.error(f"Error fetching all pictures: {str(e)}")
            return []

    def get_size_of_pictures(self) -> int:
        try:
            size = self.db.query(PictureIuModel).count()
            return size
        except Exception as e:
            self.logger.error(f"Error getting size of pictures: {str(e)}")
            return 0

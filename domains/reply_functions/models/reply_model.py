from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.sql import func
from infrastructure.database.base import Base


class PictureIuModel(Base):
    __tablename__ = "picture_iu"

    id = Column(Integer, primary_key=True, autoincrement=True)
    url = Column(Text, nullable=False)

    def __repr__(self):
        return f"PictureIuModel(id={self.id}, picture_url={self.url})"


class PictureCosplayModel(Base):
    __tablename__ = "picture_cosplay"

    id = Column(Integer, primary_key=True, autoincrement=True)
    package = Column(Integer, nullable=False)
    url = Column(Text, nullable=False)
    package_name = Column(Text, nullable=False)

    def __repr__(self):
        return f"PictureCosplayModel(id={self.id}, package={self.package}, picture_url={self.url})"


class PictureForeignModel(Base):
    __tablename__ = "picture_foreign"

    id = Column(Integer, primary_key=True, autoincrement=True)
    package = Column(Integer, nullable=False)
    url = Column(Text, nullable=False)
    package_name = Column(Text, nullable=False)

    def __repr__(self):
        return f"PictureForeignModel(id={self.id}, package={self.package}, picture_url={self.url})"


class PictureHotgirlModel(Base):
    __tablename__ = "picture_hotgirl"

    id = Column(Integer, primary_key=True, autoincrement=True)
    package = Column(Integer, nullable=False)
    url = Column(Text, nullable=False)
    package_name = Column(Text, nullable=False)

    def __repr__(self):
        return f"PictureHotgirlModel(id={self.id}, package={self.package}, picture_url={self.url})"


class PicturePornModel(Base):
    __tablename__ = "picture_porn"

    id = Column(Integer, primary_key=True, autoincrement=True)
    package = Column(Integer, nullable=False)
    url = Column(Text, nullable=False)
    package_name = Column(Text, nullable=False)

    def __repr__(self):
        return f"PicturePornModel(id={self.id}, package={self.package}, picture_url={self.url})"

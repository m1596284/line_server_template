from typing import Optional, List
from sqlalchemy.orm import Session
from infrastructure.logger import AppLogger
from linebot.models import CarouselContainer, BubbleContainer, ImageComponent, TextComponent, BoxComponent, URIAction, LinearGradientBackground


class PictureSexyRepository:
    def __init__(self, db: Session):
        self.db = db
        self.logger = AppLogger.create_logger("picture_sexy_repository")

    def get_all_pictures_by_model(self, model) -> CarouselContainer:
        try:
            objects_list = self.db.query(model).order_by(model.id).all()
            package_num = int(objects_list[0].package)
            if package_num == int(objects_list[len(objects_list) - 1].package):
                # package_num = int(objects_list[len(objects_list) - 1].package)
                package_num = 1
            else:
                package_num = package_num + 1
            picture_list = [obj for obj in objects_list if obj.package == package_num]
            bubble_container = []
            for num, picture in enumerate(picture_list):
                picture_text = picture.package_name
                if num == 0:
                    container = BubbleContainer(
                        size="giga",
                        body=BoxComponent(
                            layout="vertical",
                            margin="none",
                            padding_all="0px",
                            contents=[
                                ImageComponent(
                                    url=picture.url,
                                    size="full",
                                    aspect_mode="cover",
                                    aspect_ratio="1:1",
                                    action=URIAction(uri=picture.url),
                                ),
                                BoxComponent(
                                    layout="vertical",
                                    contents=[
                                        TextComponent(
                                            text=picture_text,
                                            size="xs",
                                            color="#ffffff",
                                            wrap=True,
                                        )
                                    ],
                                    background=LinearGradientBackground(
                                        angle="0deg",
                                        start_color="#00000099",
                                        end_color="#00000000",
                                    ),
                                    position="absolute",
                                    width="100%",
                                    height="10%",
                                    offset_bottom="0px",
                                    offset_start="0px",
                                    offset_end="0px",
                                ),
                            ],
                        ),
                    )
                else:
                    container = BubbleContainer(
                        size="giga",
                        hero=ImageComponent(
                            url=picture.url,
                            size="full",
                            aspect_mode="cover",
                            action=URIAction(uri=picture.url),
                        ),
                    )
                bubble_container.append(container)
            self.db.query(model).filter(model.id == 0).update({model.package: package_num})
            self.db.commit()
            return CarouselContainer(contents=bubble_container)
        except Exception as e:
            self.logger.error(f"Error fetching pictures from model {model.__name__}: {str(e)}")
            return []

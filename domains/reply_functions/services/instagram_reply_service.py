from ..schemas.reply_schemas import ReplyResult
from infrastructure.logger import AppLogger
from typing import List
import requests
from domains.message_processing.schemas.message_schemas import MatchResult
import instaloader
from linebot.models import (
    FlexSendMessage,
    VideoSendMessage,
    BubbleContainer,
    ImageComponent,
    URIAction,
    CarouselContainer,
    BoxComponent,
    TextComponent,
    LinearGradientBackground,
)


class InstagramReplyService:

    def __init__(self):
        self.logger = AppLogger.create_logger("ig_reply_service")
        self.headers_IG = (
            {
                "accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9",
                "accept-encoding": "gzip, deflate, br",
                "accept-language": "en-US,en;q=0.9,zh-TW;q=0.8,zh;q=0.7",
                "cache-control": "no-cache",
                "cookie": "sessionid=1169657472%3AcAG6PSg6MB6DtF%3A29",
                "pragma": "no-cache",
                "sec-ch-ua-mobile": "?0",
                "sec-fetch-dest": "document",
                "sec-fetch-mode": "navigate",
                "sec-fetch-site": "none",
                "sec-fetch-user": "?1",
                "upgrade-insecure-requests": "1",
                "user-agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/97.0.4692.99 Safari/537.36",
            },
        )

    async def generate_reply(self, match_result: MatchResult, chat_room_id: str, chat_type: str) -> List[ReplyResult]:
        try:
            # url preprocessing
            message_text = match_result.message_text.strip()
            if message_text[0:22] == "https://instagram.com/":
                message_text = f"https://www.{message_text[8:]}"
            # picture, video of post
            if "/p/" in message_text or "/reel/" in message_text:  # Instagram
                if message_text[0:31] == "https://www.instagram.com/reel/":
                    message_text = message_text.replace("/reel/", "/p/")
                shortcode = message_text[message_text.find("/p/") + 3 : message_text.find("/", message_text.find("/p/") + 3)]
                sub_page = f"https://www.instagram.com/p/{shortcode}/"

                ig = instaloader.Instaloader()
                post = instaloader.Post.from_shortcode(ig.context, shortcode)
                IG_post_title = post.caption
                IG_post_title_lines = IG_post_title.count("\n")
                if IG_post_title_lines > 6:
                    IG_post_title_ratio = "30%"
                elif IG_post_title_lines < 2:
                    IG_post_title_ratio = "12%"
                else:
                    IG_post_title_ratio = str(int(IG_post_title_lines * 5)) + "%"

                # find meida_count
                media_num = post.mediacount
                picture_list = []
                video_list = []
                if media_num > 1:
                    for each_post in post.get_sidecar_nodes():
                        if each_post.is_video:
                            video_list.append(each_post.display_url)
                            video_list.append(each_post.video_url)
                        else:
                            picture_list.append(each_post.display_url)
                elif media_num == 1 and post.is_video:
                    video_list.append(post.url)
                    video_list.append(post.video_url)
                else:
                    picture_list.append(post.url)
                # reply picture
                # reply multiple picture
                if len(picture_list) > 1:
                    bubble_container = []
                    for i in range(len(picture_list)):
                        if i == 0:
                            container = BubbleContainer(
                                size="giga",
                                body=BoxComponent(
                                    layout="vertical",
                                    margin="none",
                                    padding_all="0px",
                                    contents=[
                                        ImageComponent(
                                            url=picture_list[i],
                                            size="full",
                                            aspect_mode="cover",
                                            aspect_ratio="1:1",
                                            action=URIAction(uri=picture_list[i]),
                                        ),
                                        BoxComponent(
                                            layout="vertical",
                                            contents=[
                                                TextComponent(
                                                    text=IG_post_title,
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
                                            height=IG_post_title_ratio,
                                            offset_bottom="0px",
                                            offset_start="0px",
                                            offset_end="0px",
                                        ),
                                    ],
                                ),
                            )
                            bubble_container.append(container)
                        else:
                            container = BubbleContainer(
                                size="giga",
                                hero=ImageComponent(
                                    url=picture_list[i],
                                    size="full",
                                    aspect_mode="cover",
                                    action=URIAction(uri=picture_list[i]),
                                ),
                            )
                            bubble_container.append(container)
                    return [
                        ReplyResult(
                            type="reply",
                            message=FlexSendMessage(
                                alt_text="Multiple pictures",
                                contents=CarouselContainer(contents=bubble_container),
                            ),
                        )
                    ]
                elif len(picture_list) == 1:
                    single_url = picture_list[0]
                    bubble_container = []
                    container = BubbleContainer(
                        size="giga",
                        body=BoxComponent(
                            layout="vertical",
                            margin="none",
                            padding_all="0px",
                            contents=[
                                ImageComponent(
                                    url=single_url,
                                    size="full",
                                    aspect_mode="cover",
                                    aspect_ratio="1:1",
                                    action=URIAction(uri=single_url),
                                ),
                                BoxComponent(
                                    layout="vertical",
                                    contents=[
                                        TextComponent(
                                            text=IG_post_title,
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
                                    height=IG_post_title_ratio,
                                    offset_bottom="0px",
                                    offset_start="0px",
                                    offset_end="0px",
                                ),
                            ],
                        ),
                    )
                    bubble_container.append(container)
                    return [
                        ReplyResult(
                            type="reply",
                            message=FlexSendMessage(
                                alt_text="Multiple pictures",
                                contents=CarouselContainer(contents=bubble_container),
                            ),
                        )
                    ]

                if len(video_list) > 2:
                    # push video
                    int(len(video_list) / 2)
                    for i in range(int(len(video_list) / 2)):
                        thumbnail_url = video_list[i * 2]
                        video_url = video_list[i * 2 + 1]
                        return [ReplyResult(type="push", message=VideoSendMessage(original_content_url=video_url, preview_image_url=thumbnail_url))]
                else:
                    thumbnail_url = video_list[0]
                    video_url = video_list[1]
                    return [ReplyResult(type="reply", message=VideoSendMessage(original_content_url=video_url, preview_image_url=thumbnail_url))]
            # picture, video of story
            elif message_text[0:34] == "https://www.instagram.com/stories/":  # IG time limit
                pass
                # get IG_post_title
                # story_num = message_text[message_text.find("/", 34) + 1 : message_text.find("?")]
                # media_dict = cl.media_info(story_num).dict()
                # IG_post_title = media_dict["caption_text"]
                # if str(media_dict["video_url"]) == "None":
                #     thumbnail_url = str(media_dict["thumbnail_url"])
                #     line_bot_api.reply_message(
                #         reply_token,
                #         ImageSendMessage(
                #             original_content_url=thumbnail_url, preview_image_url=thumbnail_url
                #         ),
                #     )
                # else:
                #     thumbnail_url = str(media_dict["thumbnail_url"])
                #     video_url = str(media_dict["video_url"])
                #     line_bot_api.reply_message(
                #         reply_token,
                #         VideoSendMessage(original_content_url=video_url, preview_image_url=thumbnail_url),
                #     )
            # video of TV
            elif "/tv/" in message_text:  # IG time limit
                pass
                # get IG_post_title
                # sub_page = message_text
                # media_code = cl.media_pk_from_url(sub_page)
                # media_dict = cl.media_info(media_code).dict()
                # IG_post_title = media_dict["caption_text"]
                # thumbnail_url = str(media_dict["thumbnail_url"])
                # video_url = str(media_dict["video_url"])
                # line_bot_api.reply_message(
                #     reply_token,
                #     VideoSendMessage(original_content_url=video_url, preview_image_url=thumbnail_url),
                # )
            # picture of user
            elif message_text[0:26] == "https://www.instagram.com/":
                url_num = 5
                Main_page = message_text
                r = requests.get(Main_page, headers=self.headers_IG, timeout=10)
                start_main = r.text.find('content="https://instagram') + 9
                end_main = r.text.find('"', start_main)
                main_url = r.text[start_main:end_main]
                start = 0
                bubble_container = []
                tag_num = r.text.count("shortcode")
                post_list = []
                post_codes = []
                likecount_list = []
                likecount_nums = []
                for _ in range(tag_num):
                    start = r.text.find("shortcode", start) + 12
                    end = start + 11
                    shortcode = r.text[start:end].replace('"', "")
                    post_list.append(shortcode)
                    start_like = r.text.find("edge_liked_by", start) + 24
                    end_like = r.text.find("}", r.text.find("edge_liked_by", start) + 24)
                    try:
                        post_like = int(r.text[start_like:end_like])
                    except Exception:
                        post_like = 9999999999
                    likecount_list.append(post_like)
                for likecount_index, _ in enumerate(likecount_list):
                    try:
                        if likecount_list[likecount_index] != likecount_list[likecount_index + 1]:
                            likecount_nums.append(likecount_list[likecount_index])
                            post_codes.append(post_list[likecount_index])
                    except Exception:
                        if likecount_list[likecount_index] != likecount_list[0]:
                            likecount_nums.append(likecount_list[likecount_index])
                            post_codes.append(post_list[likecount_index])
                if len(post_codes) > url_num:
                    loop_times = url_num
                else:
                    loop_times = len(post_codes)
                container = BubbleContainer(
                    size="giga",
                    hero=ImageComponent(
                        url=main_url,
                        size="full",
                        aspect_mode="cover",
                        action=URIAction(uri=main_url),
                    ),
                )
                bubble_container.append(container)
                for opt_num in range(loop_times):
                    shortcode = post_codes[opt_num]
                    sub_page = f"https://www.instagram.com/p/{shortcode}/"
                    r_2 = requests.get(sub_page, headers=self.headers_IG, timeout=10)
                    start = 0
                    start = r_2.text.find("display_url", start) + 14
                    end = r_2.text.find(",", start) - 1
                    url_tag = r_2.text[start:end].replace("\\u0026", "&")
                    container = BubbleContainer(
                        size="giga",
                        hero=ImageComponent(
                            url=url_tag,
                            size="full",
                            aspect_mode="cover",
                            action=URIAction(uri=url_tag),
                        ),
                    )
                    bubble_container.append(container)
                return [ReplyResult(type="reply", message=FlexSendMessage(alt_text="Multiple pictures", contents=CarouselContainer(contents=bubble_container)))]

            # return [
            #     ReplyResult(
            #         type="reply",
            #         message=VideoSendMessage(original_content_url=output_url, preview_image_url=picture_url),
            #     )
            # ]
        except Exception as e:
            self.logger.error(f"function fail: {str(e)}")
            return None

import requests

headers_hashtag = {"user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.93 Safari/537.36"}
message_text = "5.87 复制打开抖音，看看【安安海外视频精选的作品】1CM巨臂大力士，打卡上班的钢铁魔术师 # 老外真... https://v.douyin.com/t5n6j1ORCgw/ 03/17 aan:/ r@R.KJ"
if message_text.find("v.douyin.com") != -1:
    input_url = message_text[message_text.find("http") : message_text.find("/", message_text.find("http") + 21) + 1]
    print(f"||| input_url: {input_url}")
    redirect_url = requests.get(input_url, headers=headers_hashtag, timeout=10).url
    print(f"||| redirect_url: {redirect_url}")
    item_ids = redirect_url[redirect_url.find("video") + 6 : redirect_url.find("?")]
else:
    redirect_url = message_text[message_text.find("http") :]
    item_ids = redirect_url[redirect_url.find("video") + 6 : redirect_url.find("?")]
redirect_url = redirect_url[: redirect_url.find("?")]
r = requests.get(redirect_url, headers=headers_hashtag, timeout=10)

# input_url = f"https://www.iesdouyin.com/web/api/v2/aweme/iteminfo/?item_ids={item_ids}"
# print(input_url)
# r = requests.get(input_url, headers=headers_hashtag, timeout=10)
output_url = r.json()["item_list"][0]["video"]["play_addr"]["url_list"][0]
picture_url = r.json()["item_list"][0]["video"]["cover"]["url_list"][0]
# picture_url = picture_url.replace("300x400","540x960")
r = requests.get(picture_url, timeout=10)
if r.text.find("Fail to handle imagesite request") > 1:
    picture_url = picture_url.replace("540x960", "300x400")

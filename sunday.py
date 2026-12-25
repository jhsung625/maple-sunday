import requests
from bs4 import BeautifulSoup

WEBHOOK_URL = "https://discord.com/api/webhooks/1586050612439810229/9DqDp6VhzTh72YYBY3adkngwe4h7XaaxCpVRBQBQhl2JLcEhzcc_z7y23vbN98nbPy21"
BASE_URL = "https://maplestory.nexon.com/News/Event"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

res = requests.get(BASE_URL, headers=headers)
soup = BeautifulSoup(res.text, "html.parser")

for item in soup.select(".event_board ul li"):
    title_el = item.select_one("dd.data p a")
    if title_el and "썬데이" in title_el.text:
        title = title_el.text.strip()
          href = title_el["href"].strip()
        if not href.startswith("/"):
            href = "/" + href
        link = "https://" + "maplestory." + "nexon.com" + href

        # 1. 공지 상세 페이지 안으로 접속
        detail_res = requests.get(link, headers=headers)
        detail_soup = BeautifulSoup(detail_res.text, "html.parser")

        # 2. 본문 영역(.new_board_con)에서 상세 이미지와 텍스트 추출
        content_box = detail_soup.select_one(".new_board_con")
        detail_img = ""
        detail_text = ""

        if content_box:
            # 본문에 포함된 모든 이미지 가져오기 (보통 첫 번째/두 번째 큰 이미지가 혜택 안내 이미지)
            imgs = [img["src"] for img in content_box.find_all("img") if img.get("src")]
            if imgs:
                detail_img = imgs[0]
            
            # 본문 텍스트 추출 (너무 길면 1000자까지만 자름)
            raw_text = content_box.get_text(separator="\n", strip=True)
            if raw_text:
                detail_text = raw_text[:1000]

        # 본문 이미지가 없으면 목록 썸네일로 대체
        if not detail_img:
            thumb_el = item.select_one("dt a img")
            detail_img = thumb_el["src"] if thumb_el else ""

        payload = {
            "username": "썬데이 메이플 알리미",
            "embeds": [{
                "title": f"☀️ {title}",
                "url": link,
                "description": detail_text if detail_text else "제목을 클릭하면 공지 페이지로 이동합니다.",
                "color": 16761095,
                "image": {"url": detail_img} if detail_img else {},
                "footer": {"text": "메이플스토리 공식 홈페이지"}
            }]
        }
        requests.post(WEBHOOK_URL, json=payload)
        break

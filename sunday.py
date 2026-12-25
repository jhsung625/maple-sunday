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

        # 2. 상세 페이지 전체에서 본문 원본 이미지 찾기 (아이콘/로고 제외)
        detail_img = ""
        all_imgs = []
        for img in detail_soup.find_all("img"):
            src = img.get("src", "")
            # 상단 메뉴 로고, 아이콘, 작은 썸네일 제외하고 실제 넥슨 CDN 본문 이미지만 추출
            if src and "nexon.com" in src and not any(x in src.lower() for x in ["logo", "icon", "btn", "common", "thumb"]):
                if src.startswith("//"):
                    src = "https:" + src
                all_imgs.append(src)

        if all_imgs:
            # 보통 첫 번째(all_imgs[0])가 메인 공지 이미지이며, 여러 장일 경우 all_imgs[1]로 변경 가능
            detail_img = all_imgs[0]

        # 본문 텍스트 추출 (안내 문구용)
        content_box = detail_soup.select_one(".new_board_con, .board_view_con, .view_con")
        detail_text = ""
        if content_box:
            raw_text = content_box.get_text(separator="\n", strip=True)
            if raw_text:
                detail_text = raw_text[:1000]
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

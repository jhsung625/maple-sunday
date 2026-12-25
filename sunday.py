import json
import requests
from playwright.sync_api import sync_playwright

# ▼ 본인의 디스코드 웹후크 URL을 큰따옴표 안에 붙여넣으세요
WEBHOOK_URL = "https://discord.com/api/webhooks/1586050612439810229/9DqDp6VhzTh72YYBY3adkngwe4h7XaaxCpVRBQBQhl2JLcEhzcc_z7y23vbN98nbPy21"
HOST = "maplestory." + "nexon.com"
EVENT_URL = "https://" + HOST + "/News/Event"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 1080})
    
    page.goto(EVENT_URL, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_timeout(2000)
    sunday_link = page.locator("a", has_text="썬데이").first
    
    if sunday_link.count() > 0:
        title = sunday_link.inner_text().strip()
        href = sunday_link.get_attribute("href")
        link = href if href.startswith("http") else "https://" + HOST + href

        page.goto(link, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(2000)

# 세로가 가로보다 긴(naturalHeight > naturalWidth) 실제 공지 본문 원본 이미지 1장만 추출
        high_res_imgs = page.evaluate("""() => {
            const imgs = Array.from(document.querySelectorAll('img'));
            return imgs
                .filter(img => img.naturalWidth >= 500 && img.naturalHeight > img.naturalWidth && img.src.includes('http'))
                .sort((a, b) => b.naturalHeight - a.naturalHeight)
                .map(img => img.src);
        }""")
        unique_imgs = list(dict.fromkeys(high_res_imgs))[:1]

        # 1. 제목과 링크 카드 먼저 전송
        payload = {
            "username": "썬데이 메이플 알리미",
            "embeds": [{
                "title": f"☀️ {title}",
                "url": link,
                "description": "이미지를 클릭한 뒤 [원본 열기]를 누르면 100% 원본 화질로 볼 수 있습니다.",
                "color": 16761095
            }]
        }

        # 2. 원본 이미지를 직접 다운로드하여 디스코드 파일 첨부(multipart)로 업로드
        files = {}
        for idx, img_url in enumerate(unique_imgs[:4]):
            img_data = requests.get(img_url).content
            files[f"file{idx}"] = (f"sunday_{idx}.png", img_data, "image/png")

        if files:
            requests.post(
                WEBHOOK_URL,
                data={"payload_json": json.dumps(payload)},
                files=files
            )
        else:
            requests.post(WEBHOOK_URL, json=payload)

    browser.close()

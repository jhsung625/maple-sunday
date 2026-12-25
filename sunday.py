import requests
from playwright.sync_api import sync_playwright

# ▼ 본인의 디스코드 웹후크 URL을 큰따옴표 안에 붙여넣으세요
WEBHOOK_URL = "https://discord.com/api/webhooks/1586050612439810229/9DqDp6VhzTh72YYBY3adkngwe4h7XaaxCpVRBQBQhl2JLcEhzcc_z7y23vbN98nbPy21"
HOST = "maplestory." + "nexon.com"
EVENT_URL = "https://" + HOST + "/News/Event"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1280, "height": 1080})
    
    # 1. 이벤트 목록 접속
    page.goto(EVENT_URL, wait_until="networkidle")
    
    # '썬데이'가 포함된 첫 번째 게시글 링크 찾기
    sunday_link = page.locator("a", has_text="썬데이").first
    if sunday_link.count() > 0:
        title = sunday_link.inner_text().strip()
        href = sunday_link.get_attribute("href")
        link = href if href.startswith("http") else "https://" + HOST + href

        # 2. 실제 공지 상세 페이지로 이동하여 본문 이미지 로딩 대기
        page.goto(link, wait_until="networkidle")
        page.wait_for_timeout(2000) # 이미지 완전 로딩을 위해 2초 대기

        # 3. 화면에 렌더링된 이미지 중 가로 크기가 500px 이상인 고화질 본문 이미지만 추출
        high_res_imgs = page.evaluate("""() => {
            const imgs = Array.from(document.querySelectorAll('img'));
            return imgs
                .filter(img => img.naturalWidth >= 500 && img.src.includes('http'))
                .map(img => img.src);
        }""")

        # 중복 제거
        unique_imgs = list(dict.fromkeys(high_res_imgs))

        # 4. 디스코드 임베드 구성 (본문 고화질 이미지 최대 4장까지 표시)
        embeds_list = []
        if unique_imgs:
            for idx, img_url in enumerate(unique_imgs[:4]):
                embed = {
                    "url": link,
                    "color": 16761095,
                    "image": {"url": img_url}
                }
                if idx == 0:
                    embed["title"] = f"☀️ {title}"
                if idx == len(unique_imgs[:4]) - 1:
                    embed["footer"] = {"text": "메이플스토리 공식 홈페이지"}
                embeds_list.append(embed)
        else:
            embeds_list.append({
                "title": f"☀️ {title}",
                "url": link,
                "description": "제목을 클릭하면 공지 상세 페이지로 이동합니다.",
                "color": 16761095,
                "footer": {"text": "메이플스토리 공식 홈페이지"}
            })

        requests.post(WEBHOOK_URL, json={
            "username": "썬데이 메이플 알리미",
            "embeds": embeds_list
        })

    browser.close()

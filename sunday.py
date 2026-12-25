import requests
from bs4 import BeautifulSoup

WEBHOOK_URL = "https://discord.com/api/webhooks/1586037881980592198/LA7h3dOLtz0or6tu6CM4c0tpnNqtrltYVwKjbMZh-HcR-9S0cLfMAXvCWLNGb73z-R0e"
URL = "https://maplestory.nexon.com/News/Event"

headers = {"User-Agent": "Mozilla/5.0"}
res = requests.get(URL, headers=headers)
soup = BeautifulSoup(res.text, "html.parser")

for item in soup.select(".event_board ul li"):
    title_el = item.select_one("dd.data p a")
    if title_el and "썬데이" in title_el.text:
        title = title_el.text.strip()
        link = "https://maplestory.nexon.com/News/Event" + title_el["href"]
        img_el = item.select_one("dt a img")
        img_url = img_el["src"] if img_el else ""

        payload = {
            "username": "썬데이 메이플 알리미",
            "embeds": [{
                "title": f"☀️ {title}",
                "url": link,
                "color": 16761095,
                "image": {"url": img_url},
                "footer": {"text": "메이플스토리 공식 홈페이지"}
            }]
        }
        requests.post(WEBHOOK_URL, json=payload)
        break

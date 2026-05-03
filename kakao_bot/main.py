import requests
from bs4 import BeautifulSoup
import json
import os
from datetime import datetime
import schedule
import time

# ──────────────────────────────────────────
# 1. Telegram 봇 설정
# ──────────────────────────────────────────
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "8322326360:AAFoRzPYE0USsfHThkB3oRLCXXjMzn1RE7o")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "8659507057")

def send_telegram_message(text: str):
    """Telegram으로 메시지 전송"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "HTML"
    }
    res = requests.post(url, json=payload)
    if res.status_code == 200:
        print("✅ Telegram 전송 성공")
    else:
        print(f"❌ 전송 실패: {res.text}")


# ──────────────────────────────────────────
# 2. 이미 보낸 공고 추적 (중복 방지)
# ──────────────────────────────────────────
SEEN_FILE = "seen_posts.json"

def load_seen() -> set:
    if os.path.exists(SEEN_FILE):
        with open(SEEN_FILE, "r") as f:
            return set(json.load(f))
    return set()

def save_seen(seen: set):
    with open(SEEN_FILE, "w") as f:
        json.dump(list(seen), f)


# ──────────────────────────────────────────
# 3. 공고 크롤링 함수들
# ──────────────────────────────────────────
KEYWORDS = ["창업", "스타트업", "AI", "인공지능", "강사", "멘토", "지원사업", "공모"]

def is_relevant(title: str) -> bool:
    return any(kw in title for kw in KEYWORDS)

def crawl_k_startup() -> list[dict]:
    """K-Startup 창업지원 공고"""
    posts = []
    try:
        url = "https://www.k-startup.go.kr/web/contents/bizpbanc-ongoing.do"
        res = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(res.text, "html.parser")

        items = soup.select(".board-list li") or soup.select("table tbody tr")
        for item in items[:20]:
            title_el = item.select_one("a") or item.select_one("td")
            if not title_el:
                continue
            title = title_el.get_text(strip=True)
            link = title_el.get("href", "")
            if link and not link.startswith("http"):
                link = "https://www.k-startup.go.kr" + link
            if is_relevant(title):
                posts.append({"title": title, "link": link, "source": "K-Startup"})
    except Exception as e:
        print(f"K-Startup 크롤링 오류: {e}")
    return posts

def crawl_bizinfo() -> list[dict]:
    """중소기업 지원사업 정보 (bizinfo.go.kr)"""
    posts = []
    try:
        url = "https://www.bizinfo.go.kr/web/lay1/bbs/S1T122C128/AS/74/list.do"
        res = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(res.text, "html.parser")

        rows = soup.select("table tbody tr")
        for row in rows[:20]:
            cols = row.select("td")
            if len(cols) < 2:
                continue
            title_el = row.select_one("a")
            if not title_el:
                continue
            title = title_el.get_text(strip=True)
            link = title_el.get("href", "")
            if link and not link.startswith("http"):
                link = "https://www.bizinfo.go.kr" + link
            if is_relevant(title):
                posts.append({"title": title, "link": link, "source": "BizInfo"})
    except Exception as e:
        print(f"BizInfo 크롤링 오류: {e}")
    return posts

def crawl_hrd() -> list[dict]:
    """HRD-Net 강사 공고"""
    posts = []
    try:
        url = "https://www.hrd.go.kr/hrdp/co/pcobo/PCOBO0100P.do"
        res = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        soup = BeautifulSoup(res.text, "html.parser")

        items = soup.select(".list-type li") or soup.select("table tbody tr")
        for item in items[:20]:
            title_el = item.select_one("a")
            if not title_el:
                continue
            title = title_el.get_text(strip=True)
            link = title_el.get("href", "")
            if link and not link.startswith("http"):
                link = "https://www.hrd.go.kr" + link
            if is_relevant(title):
                posts.append({"title": title, "link": link, "source": "HRD-Net"})
    except Exception as e:
        print(f"HRD-Net 크롤링 오류: {e}")
    return posts


# ──────────────────────────────────────────
# 4. 메인 실행 함수
# ──────────────────────────────────────────
def check_and_notify():
    print(f"\n🔍 공고 확인 중... [{datetime.now().strftime('%Y-%m-%d %H:%M')}]")

    seen = load_seen()
    all_posts = crawl_k_startup() + crawl_bizinfo() + crawl_hrd()

    new_posts = [p for p in all_posts if p["title"] not in seen]

    if not new_posts:
        print("새 공고 없음")
        return

    # Telegram 메시지 구성
    msg = f"📢 <b>새 공고 알림</b> ({datetime.now().strftime('%m/%d %H:%M')})\n"
    msg += "=" * 30 + "\n"
    for p in new_posts[:5]:  # 한 번에 최대 5개
        msg += f"\n<b>[{p['source']}]</b>\n{p['title']}\n{p['link']}\n"

    send_telegram_message(msg)

    # 본 공고 저장
    for p in new_posts:
        seen.add(p["title"])
    save_seen(seen)
    print(f"✅ {len(new_posts)}개 새 공고 전송 완료")


# ──────────────────────────────────────────
# 5. 스케줄러 (매일 오전 9시, 오후 2시 실행)
# ──────────────────────────────────────────
if __name__ == "__main__":
    check_and_notify()  # 첫 실행 즉시 체크

    schedule.every().day.at("09:00").do(check_and_notify)
    schedule.every().day.at("14:00").do(check_and_notify)

    print("🤖 봇 실행 중... (Ctrl+C로 종료)")
    while True:
        schedule.run_pending()
        time.sleep(60)

import requests

TELEGRAM_BOT_TOKEN = "8322326360:AAFoRzPYE0USsfHThkB3oRLCXXjMzn1RE7o"
TELEGRAM_CHAT_ID = "8659507057"

def send_test_message():
    """Telegram 테스트 메시지 전송"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": "🧪 <b>테스트 메시지</b>\n\n봇이 정상 작동합니다! ✅\n\n이제 공고가 올 때마다 알림을 받을 거예요! 📢",
        "parse_mode": "HTML"
    }
    res = requests.post(url, json=payload)
    if res.status_code == 200:
        print("✅ 테스트 메시지 전송 성공!")
    else:
        print(f"❌ 전송 실패: {res.text}")

if __name__ == "__main__":
    send_test_message()

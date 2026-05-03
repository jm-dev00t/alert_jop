from PyKakao import Message

API = Message(service_key="946c69d6942bd99b5caa4480638678b1")

auth_url = API.get_url_for_generating_code()
print("아래 URL을 브라우저에서 열어주세요:")
print(auth_url)
print("\n⚠️  중요: URL을 열 때 동의 화면에서")
print("   → '카카오톡 메시지 전송' 항목을 반드시 ✅ 체크하세요!")
print("   → 그 다음 '동의 및 계속' 클릭")

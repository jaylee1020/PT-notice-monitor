import os
from dotenv import load_dotenv

load_dotenv()

# API 설정
SEOUL_BUS_API_KEY = os.getenv("SEOUL_BUS_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# 모니터링 대상 정류소
# 은마치안센터 정류소 (arsId: 서울 버스 API 정류소 고유 ID)
# 실제 arsId는 find_stop.py 로 검색하거나 아래 스크립트로 확인하세요.
TARGET_STOP_NAME = "은마치안센터"

# 모니터링할 버스 노선
TARGET_BUSES = ["143", "2413", "3011"]

# 모니터링 시간대 (월~목, 07:30 ~ 08:10)
MONITOR_DAYS = [0, 1, 2, 3]  # 0=월, 1=화, 2=수, 3=목
MONITOR_START = "07:30"
MONITOR_END = "08:10"

# 조회 주기 (초)
POLL_INTERVAL_SECONDS = 60

# 도착 임박 알림 기준 (분 이하일 때 알림)
ALERT_WITHIN_MINUTES = 5

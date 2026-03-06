# PT Notice Monitor — 은마치안센터 버스 알림

**은마치안센터** 정류소에서 **143 · 2413 · 3011번** 버스가
**월~목 오전 7:30 ~ 8:10** 사이에 **5분 이내** 도착할 때 텔레그램으로 알림을 보냅니다.

---

## 빠른 시작

### 1. 의존성 설치

```bash
pip install -r requirements.txt
```

### 2. 환경 변수 설정

```bash
cp .env.example .env
# .env 파일을 열어 아래 값을 채웁니다
```

`.env` 파일:

```
SEOUL_BUS_API_KEY=...   # 공공데이터포털 API 인증키
TELEGRAM_BOT_TOKEN=...  # 텔레그램 봇 토큰
TELEGRAM_CHAT_ID=...    # 텔레그램 채팅 ID
```

#### 서울 버스 API 키 발급

1. [공공데이터포털](https://www.data.go.kr) 회원가입
2. **서울특별시\_버스도착정보조회 서비스** 검색 → 활용신청
3. 발급된 **일반 인증키(Decoding)** 를 `.env`에 입력

#### 텔레그램 봇 설정

1. 텔레그램에서 **@BotFather** → `/newbot` 으로 봇 생성 → 토큰 복사
2. 생성한 봇에게 메시지를 하나 보냄
3. 아래 URL에서 `chat_id` 확인:
   ```
   https://api.telegram.org/bot<TOKEN>/getUpdates
   ```

### 3. 정류소 ID 확인 (최초 1회)

```bash
python find_stop.py 은마치안센터
```

출력된 `arsId`가 config.py의 `TARGET_STOP_NAME`과 매칭되는지 확인합니다.

### 4. 실행

```bash
python monitor.py
```

---

## 설정 변경 (`config.py`)

| 항목 | 기본값 | 설명 |
|------|--------|------|
| `TARGET_STOP_NAME` | `은마치안센터` | 정류소 검색 키워드 |
| `TARGET_BUSES` | `["143", "2413", "3011"]` | 모니터링 버스 노선 |
| `MONITOR_DAYS` | `[0, 1, 2, 3]` | 월(0)~목(3) |
| `MONITOR_START` | `07:30` | 시작 시간 |
| `MONITOR_END` | `08:10` | 종료 시간 |
| `POLL_INTERVAL_SECONDS` | `60` | 조회 주기(초) |
| `ALERT_WITHIN_MINUTES` | `5` | 알림 기준(분 이하) |

---

## 파일 구조

```
PT-notice-monitor/
├── monitor.py       # 메인 모니터링 스크립트
├── bus_api.py       # 서울 버스 API 클라이언트
├── notifier.py      # 텔레그램 알림 모듈
├── config.py        # 설정 값
├── find_stop.py     # 정류소 arsId 검색 유틸리티
├── requirements.txt
└── .env.example
```

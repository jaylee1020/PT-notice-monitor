"""
은마치안센터 버스 도착 모니터
- 대상 버스: 143, 2413, 3011
- 모니터링 시간: 월~목 07:30 ~ 08:10
- 도착 임박(5분 이내) 시 텔레그램 알림
"""
import logging
import time
from datetime import datetime, date

import schedule

import config
from bus_api import (
    search_stops_by_name,
    get_arrival_info,
    filter_target_buses,
    format_arrival,
    parse_arrival_minutes,
)
from notifier import send_message

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# 캐시: (날짜, 노선) → 이미 알림 보낸 도착 시각
_notified: dict[tuple, set] = {}


def _is_monitoring_window() -> bool:
    now = datetime.now()
    if now.weekday() not in config.MONITOR_DAYS:
        return False
    current_time = now.strftime("%H:%M")
    return config.MONITOR_START <= current_time <= config.MONITOR_END


def _resolve_stop_id() -> str | None:
    """정류소 arsId를 이름으로 검색하여 반환."""
    stops = search_stops_by_name(config.TARGET_STOP_NAME)
    if not stops:
        logger.error("정류소를 찾을 수 없음: %s", config.TARGET_STOP_NAME)
        return None
    # 가장 유사한 이름 우선 선택
    for stop in stops:
        if config.TARGET_STOP_NAME in stop.get("stNm", ""):
            logger.info("정류소 확인: %s (arsId=%s)", stop["stNm"], stop["arsId"])
            return stop["arsId"]
    # 첫 번째 결과 사용
    stop = stops[0]
    logger.info("정류소 확인: %s (arsId=%s)", stop["stNm"], stop["arsId"])
    return stop["arsId"]


def check_arrivals(ars_id: str) -> None:
    """버스 도착 정보를 조회하고 임박 시 알림 전송."""
    if not _is_monitoring_window():
        return

    arrivals = get_arrival_info(ars_id)
    targets = filter_target_buses(arrivals, config.TARGET_BUSES)

    if not targets:
        logger.info("현재 모니터링 버스 정보 없음")
        return

    today = date.today()
    alert_lines = []

    for item in targets:
        route = item.get("rtNm", "?")
        first_min, second_min = parse_arrival_minutes(item)

        for idx, minutes in enumerate([first_min, second_min], start=1):
            if minutes is None:
                continue
            if minutes <= config.ALERT_WITHIN_MINUTES:
                key = (today, route, idx)
                if key not in _notified.get((today, route), set()):
                    alert_lines.append(format_arrival(item))
                    _notified.setdefault((today, route), set()).add(idx)
                    break  # 노선당 하나의 알림만 전송

        # 알림 미해당이어도 상태 로깅
        logger.info("[%s번] %s | %s", route, item.get("arrmsg1", "-"), item.get("arrmsg2", "-"))

    if alert_lines:
        now_str = datetime.now().strftime("%H:%M")
        header = f"🚌 <b>은마치안센터 버스 도착 임박</b> ({now_str})\n"
        body = "\n".join(alert_lines)
        send_message(header + body)


def run() -> None:
    logger.info("버스 모니터 시작 (대상: %s)", ", ".join(config.TARGET_BUSES))

    ars_id = _resolve_stop_id()
    if not ars_id:
        logger.error("정류소 ID를 가져올 수 없어 종료합니다.")
        return

    # 매 분마다 체크
    schedule.every(config.POLL_INTERVAL_SECONDS).seconds.do(check_arrivals, ars_id=ars_id)

    # 시작 즉시 한 번 실행
    check_arrivals(ars_id)

    while True:
        schedule.run_pending()
        time.sleep(1)


if __name__ == "__main__":
    run()

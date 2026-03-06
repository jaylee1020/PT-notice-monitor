"""
서울 버스 도착 정보 API 클라이언트
공공데이터포털 서울특별시_버스도착정보조회 서비스 사용
"""
import logging
import requests
from config import SEOUL_BUS_API_KEY

logger = logging.getLogger(__name__)

BASE_URL = "http://ws.bus.go.kr/api/rest"


def _get(endpoint: str, params: dict) -> dict | None:
    params["serviceKey"] = SEOUL_BUS_API_KEY
    params["resultType"] = "json"
    try:
        response = requests.get(f"{BASE_URL}{endpoint}", params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        if data.get("msgBody") is None:
            logger.warning("API 응답에 msgBody 없음: %s", data)
            return None
        return data
    except requests.RequestException as e:
        logger.error("버스 API 요청 실패: %s", e)
        return None


def search_stops_by_name(stop_name: str) -> list[dict]:
    """정류소 이름으로 검색하여 정류소 목록 반환."""
    data = _get("/stationinfo/getStationByName", {"stSrch": stop_name})
    if not data:
        return []
    items = data["msgBody"].get("itemList", [])
    if isinstance(items, dict):
        items = [items]
    return items


def get_arrival_info(ars_id: str) -> list[dict]:
    """정류소 arsId 기준 모든 버스 도착 정보 반환."""
    data = _get("/arrive/getArrInfoByRouteAll", {"arsId": ars_id})
    if not data:
        return []
    items = data["msgBody"].get("itemList", [])
    if isinstance(items, dict):
        items = [items]
    return items


def filter_target_buses(arrivals: list[dict], target_buses: list[str]) -> list[dict]:
    """도착 정보 중 모니터링 대상 버스만 필터링."""
    result = []
    for item in arrivals:
        route_name = item.get("rtNm", "").strip()
        if route_name in target_buses:
            result.append(item)
    return result


def parse_arrival_minutes(item: dict) -> tuple[int | None, int | None]:
    """
    도착 예정 시간(분) 파싱.
    arrmsg1, arrmsg2 예: '3분후[2번째 전]', '곧 도착', '운행종료'
    반환: (첫번째 버스 도착분, 두번째 버스 도착분) — None이면 정보 없음
    """
    def parse_msg(msg: str) -> int | None:
        if not msg:
            return None
        msg = msg.strip()
        if "곧 도착" in msg or "도착" in msg:
            return 0
        if "분" in msg:
            try:
                return int(msg.split("분")[0].strip())
            except ValueError:
                return None
        return None

    first = parse_msg(item.get("arrmsg1", ""))
    second = parse_msg(item.get("arrmsg2", ""))
    return first, second


def format_arrival(item: dict) -> str:
    """버스 도착 정보를 읽기 쉬운 문자열로 변환."""
    route = item.get("rtNm", "?")
    msg1 = item.get("arrmsg1", "-")
    msg2 = item.get("arrmsg2", "-")
    station_next = item.get("stationNm1", "")
    return f"[{route}번] 첫번째: {msg1} | 두번째: {msg2}" + (
        f" (현재위치: {station_next})" if station_next else ""
    )

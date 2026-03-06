"""
정류소 arsId 검색 유틸리티.
실행: python find_stop.py <검색어>
예:  python find_stop.py 은마치안센터
"""
import sys
from bus_api import search_stops_by_name


def main():
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "은마치안센터"
    print(f"'{query}' 검색 중...")
    stops = search_stops_by_name(query)
    if not stops:
        print("검색 결과 없음.")
        return
    print(f"\n{'정류소명':<20} {'arsId':<10} {'노선수':<6} {'위치'}")
    print("-" * 60)
    for s in stops:
        print(
            f"{s.get('stNm', ''):<20} "
            f"{s.get('arsId', ''):<10} "
            f"{s.get('stRouteCount', ''):<6} "
            f"{s.get('posX', '')} / {s.get('posY', '')}"
        )


if __name__ == "__main__":
    main()

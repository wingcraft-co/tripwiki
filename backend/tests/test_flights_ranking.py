"""Flight hub contract: real local snapshots, no collector or network transport."""
import json
import re
import socket
from html import escape

import pytest

from app import db, main
from app.seed_data import DESTINATION_MAP

API = "/api/flights/ranking"
BASE = "https://example.test"


@pytest.fixture(autouse=True)
def environment(monkeypatch, tmp_path):
    def reject_network(*args, **kwargs):
        pytest.fail("Flight hub must not open an outbound connection")

    monkeypatch.setattr(socket.socket, "connect", reject_network)
    monkeypatch.setenv("PUBLIC_BASE_URL", BASE)
    monkeypatch.delenv("TRAVELPAYOUTS_API_TOKEN", raising=False)
    monkeypatch.setenv("TRAVELPAYOUTS_MARKER", "123")
    monkeypatch.setattr(main, "CONFIG_PATH", tmp_path / "affiliates.json")
    monkeypatch.setattr(main, "STATIC_DIR", tmp_path / "no-build")


def snapshot(code, today, typical, transfers=0, day="2025-01-15"):
    db.upsert_flight_price_snapshot("SEL", code, "KRW", day, {
        "sample_count": 4, "min_price": today, "median_price": today, "p25_price": today,
        "p75_price": today, "annual_p75_price": typical, "transfers": transfers,
        "affiliate_path": f"/search/SEL1212{code}16121?t=KE",
    })


@pytest.mark.parametrize("configured", [False, True])
def test_no_history_still_returns_all_overseas_routes(api, monkeypatch, configured):
    if configured:
        monkeypatch.setenv("TRAVELPAYOUTS_API_TOKEN", "fixture")
    r = api.get(API).json()
    assert r["origin"] == {"code": "SEL", "label": "서울 (인천, 김포)", "currency": "KRW"}
    assert r["observed_date"] is None and r["last_sync_at"] is None
    assert r["summary"] == dict(total_routes=39, available_count=0, cheap_count=0, normal_count=0,
                                high_count=0, unavailable_count=39, direct_count=0)
    assert len(r["routes"]) == 39
    assert {x["dest_id"] for x in r["routes"]} == DESTINATION_MAP.keys() - {"kr-seoul"}
    state = "unavailable" if configured else "not_configured"
    assert r["freshness"]["flight_price"]["source"] == state
    for x in r["routes"]:
        assert x["price"]["state"] == state
        assert x["display_today_price"] is None and x["display_typical_price"] is None
    assert "수수료" in r["travel_brands_disclosure"]


def test_ranking_and_shared_price_contract(api, monkeypatch):
    monkeypatch.setenv("TRAVELPAYOUTS_API_TOKEN", "fixture")
    snapshot("TYO", 200500, 401000)
    snapshot("OSA", 200500, 401000)
    snapshot("SIN", 100250, 200500, transfers=1)
    snapshot("TPE", 300000, 300000)
    snapshot("BKK", 90000, 60000, transfers=None, day="2025-01-16")
    db.finish_sync_log(db.start_sync_log("fixture", 0), "success", 0, False, 0, 0)
    data = api.get(API).json()
    routes = data["routes"]
    assert [x["airport_code"] for x in routes[:5]] == ["SIN", "TYO", "OSA", "TPE", "BKK"]
    assert all(x["price"]["state"] == "unavailable" for x in routes[5:])
    names = [x["city_ko"] for x in routes[5:]]
    assert names == sorted(names)
    assert data["summary"] == dict(total_routes=39, available_count=5, cheap_count=3, normal_count=1,
                                   high_count=1, unavailable_count=34, direct_count=3)
    assert data["observed_date"] == "2025-01-16"
    assert data["last_sync_at"] == db.get_latest_sync_log()["finished_at"]
    trip = api.get("/api/trip?from=KR&to=jp-tokyo").json()
    assert routes[1] == {
        "dest_id": "jp-tokyo", "city_ko": "도쿄", "city_en": "Tokyo", "country_ko": "일본",
        "country_code": "JP", "flag": "🇯🇵", "region": "동아시아", "city_url": "/city/jp-tokyo",
        "flight_hours_from_kr": DESTINATION_MAP["jp-tokyo"]["flight_hours_from_kr"],
        "airport_code": "TYO", "airport_label": "도쿄 (나리타, 하네다)",
        "google_flights_url": trip["flight_search"]["google_flights_url"], "price": trip["flight_search"]["price"],
        "display_today_price": 201000, "display_typical_price": 401000,
    }
    assert data["freshness"]["schedule_label"] == trip["freshness"]["schedule_label"]
    assert data["freshness"]["items"]["flight_price"] == api.get("/api/trip?to=th-bangkok").json()["freshness"]["items"]["flight_price"]


def test_cache_hit_and_invalidation(api):
    first = api.get(API)
    assert first.headers["X-TripWiki-Cache"] == "MISS"
    assert first.headers["Cache-Control"] == "public, max-age=60, s-maxage=600, stale-while-revalidate=3600"
    assert api.get(API).headers["X-TripWiki-Cache"] == "HIT"
    snapshot("TYO", 200001, 250000)
    changed = api.get(API)
    assert changed.headers["X-TripWiki-Cache"] == "MISS"
    assert changed.json()["summary"]["available_count"] == 1


def test_canonical_document_and_discovery(api):
    snapshot("TYO", 200500, 401000)
    snapshot("FUK", 105000, 100000, transfers=1)
    notice = "예약 <제휴> 수수료 안내"
    main.CONFIG_PATH.write_text(json.dumps({"travel_brands_disclosure": notice}))
    html = api.get("/flights").text
    data = api.get(API).json()
    meta = data["page_meta"]
    assert f'<title>지금 싼 해외 항공권 순위 | 39개 도시 직항 왕복 시세 비교 — 트립위키</title>' in html
    assert f'<link rel="canonical" href="{BASE}/flights">' in html
    assert meta["canonical"] == BASE + "/flights" and meta["og_type"] == "website"
    schema = json.loads(re.search(r'<script id="trip-schema"[^>]*>(.*?)</script>', html).group(1))
    assert schema == meta["schema"]
    assert [s["@type"] for s in schema["@graph"]] == ["CollectionPage", "ItemList", "BreadcrumbList"]
    paths = [r["city_url"] for r in data["routes"]]
    assert [e["url"] for e in schema["@graph"][1]["itemListElement"]] == [BASE + p for p in paths]
    assert re.findall(r'<a href="(/city/[^\"]+)"', html) == paths
    assert "약 201,000원 · 평균 대비 -50% · 직항" in html and "평균 대비 +5% · 경유" in html
    assert "시세 확인 2개" in html and "시세 미확인 37개" in html
    assert escape(notice) in html and notice not in html
    route = data["routes"][0]
    for url in [route["google_flights_url"], route["price"]["affiliate_url"]]:
        assert f'href="{escape(url)}" rel="sponsored noopener noreferrer"' in html
    assert api.head("/flights").status_code == 200
    for request in (api.get, api.head):
        redirect = request("/flights/", follow_redirects=False)
        assert (redirect.status_code, redirect.headers["Location"]) == (301, "/flights")
    assert '<a href="/flights">' in api.get("/").text
    assert f"<loc>{BASE}/flights</loc>" in api.get("/sitemap.xml").text
    assert f"({BASE}/flights)" in api.get("/llms.txt").text

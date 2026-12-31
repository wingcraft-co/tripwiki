"""Integration tests for the 4 comparison hubs (/flights, /tools/voltage, /tools/entry, /tools/holidays)."""

from __future__ import annotations

import json
from datetime import date, datetime, timezone
from html import escape

import pytest

from app import db, main
from app.holidays import country_events


def _seed_fare(origin: str, dest: str, currency: str, observed: str, today_p75: int, annual_p75: int, is_direct: bool = True):
    db.upsert_flight_price_snapshot(
        origin,
        dest,
        currency,
        observed,
        {
            "min_price": today_p75,
            "median_price": today_p75,
            "p25_price": today_p75,
            "p75_price": today_p75,
            "sample_count": 12,
            "transfers": 0 if is_direct else 1,
            "affiliate_path": "/search/SEL2812TYO01011",
            "annual_p75_price": annual_p75,
            "sample_depart_date": "2026-12-28",
            "sample_return_date": "2027-01-01",
        },
    )


def test_flights_ranking_api_cache_sort_and_multi_origin(api, monkeypatch):
    monkeypatch.setenv("TRAVELPAYOUTS_API_TOKEN", "fixture-token")
    monkeypatch.setenv("TRAVELPAYOUTS_MARKER", "123456")
    today = datetime.now(timezone.utc).date().isoformat()
    _seed_fare("SEL", "TYO", "KRW", today, 280000, 400000, is_direct=True)
    _seed_fare("SEL", "BKK", "KRW", today, 520000, 420000, is_direct=False)
    _seed_fare("NYC", "LON", "USD", today, 540, 720, is_direct=True)

    r1 = api.get("/api/flights/ranking", params={"from": "KR", "lang": "ko"})
    r2 = api.get("/api/flights/ranking", params={"from": "KR", "lang": "ko"})
    assert r1.status_code == 200 and r1.headers["x-tripwiki-cache"] == "MISS"
    assert r2.headers["x-tripwiki-cache"] == "HIT"
    assert "Accept-Language" in r1.headers["vary"]

    data = r1.json()
    assert data["origin"]["code"] == "SEL" and data["origin"]["currency"] == "KRW"
    assert data["summary"]["total_routes"] == 39
    assert data["summary"]["available_count"] == 2
    assert data["summary"]["direct_count"] == 1
    assert data["summary"]["stops_count"] == 1
    assert data["summary"]["annual_baseline_count"] == 2
    assert data["summary"]["history_baseline_count"] == 0
    assert data["routes"][0]["dest_id"] == "jp-tokyo"
    assert data["routes"][1]["dest_id"] == "th-bangkok"
    assert all(r["price"]["state"] != "available" for r in data["routes"][2:])

    # Multi-origin + EN localization support
    en_resp = api.get("/api/flights/ranking", params={"from": "US", "lang": "en"})
    en_data = en_resp.json()
    assert en_data["origin"]["code"] == "NYC" and en_data["origin"]["currency"] == "USD"
    assert en_data["routes"][0]["dest_id"] == "gb-london"
    assert en_data["routes"][0]["display_today_price"] == 540

    # SSR: Google Flights must NOT carry rel="sponsored"; affiliate link MUST carry it.
    html_resp = api.get("/flights", params={"from": "KR", "lang": "ko"})
    assert html_resp.status_code == 200
    assert "Accept-Language" in html_resp.headers["vary"]
    assert 'rel="noopener noreferrer">Google 항공편</a>' in html_resp.text
    assert 'rel="sponsored noopener noreferrer">Aviasales에서 확인 (제휴)</a>' in html_resp.text
    redir = api.get("/flights/?from=US", follow_redirects=False)
    assert redir.status_code == 301 and redir.headers["location"] == "/flights?from=US"


def test_voltage_tool_api_origin_switch_and_en_monetization(api, tmp_path, monkeypatch):
    cfg = tmp_path / "affiliates.json"
    cfg.write_text(
        json.dumps({
            "coupang_disclosure": "쿠팡 고지",
            "global_gear_disclosure_en": "Amazon Associate disclosure",
            "gear_items": [
                {"id": "multi-adapter", "name": "KR Adapter", "reason": "r", "tag_label": "t", "price_hint": "p", "url": "https://link.coupang.com/a/test"}
            ],
            "global_gear_items": [
                {"id": "multi-adapter", "name": "Global Adapter", "reason": "r", "tag_label": "t", "price_hint": "p", "url": "https://www.amazon.com/dp/B000TEST"}
            ],
        }),
        encoding="utf-8",
    )
    monkeypatch.setattr(main, "CONFIG_PATH", cfg)

    kr1 = api.get("/api/tools/voltage", params={"from": "KR", "lang": "ko"})
    kr2 = api.get("/api/tools/voltage", params={"from": "KR", "lang": "ko"})
    assert kr1.status_code == 200 and kr1.headers["x-tripwiki-cache"] == "MISS"
    assert kr2.headers["x-tripwiki-cache"] == "HIT"
    kr = kr1.json()
    assert kr["summary"]["total_cities"] == 39 and kr["summary"]["total_countries"] == 24
    assert kr["summary"]["voltage_mismatch_count"] > 0
    assert kr["adapter_item"]["url"] == "https://link.coupang.com/a/test"

    # US-E alias resolves to US (120V), where 220-240V cities become voltage_mismatch, and EN uses global gear.
    us_en = api.get("/api/tools/voltage", params={"from": "US-E", "lang": "en"}).json()
    assert us_en["origin"]["code"] == "US" and us_en["origin"]["voltage"] == 120
    assert us_en["summary"]["voltage_mismatch_count"] > 20
    assert us_en["adapter_item"]["url"] == "https://www.amazon.com/dp/B000TEST"
    assert us_en["adapter_disclosure"] == "Amazon Associate disclosure"

    redir = api.get("/tools/voltage/?from=JP", follow_redirects=False)
    assert redir.status_code == 301 and redir.headers["location"] == "/tools/voltage?from=JP"
    doc = api.get("/tools/voltage", params={"lang": "en"})
    assert doc.status_code == 200 and "Global Voltage" in doc.text and "FAQPage" in doc.text


def test_entry_tool_api_and_ssr(api):
    r1 = api.get("/api/tools/entry", params={"lang": "ko"})
    r2 = api.get("/api/tools/entry", params={"lang": "ko"})
    assert r1.status_code == 200 and r1.headers["x-tripwiki-cache"] == "MISS"
    assert r2.headers["x-tripwiki-cache"] == "HIT"
    data = r1.json()
    assert data["summary"]["total_countries"] == 24
    assert data["summary"]["total_cities"] == 39
    assert data["summary"]["verified_count"] == 18
    # Unverified countries keep verified_at as None (never fabricated).
    assert sum(1 for i in data["items"] if i["verified_at"] is None) == 6

    en_doc = api.get("/tools/entry", params={"lang": "en"})
    assert en_doc.status_code == 200 and "FAQPage" in en_doc.text and "Accept-Language" in en_doc.headers["vary"]
    redir = api.get("/tools/entry/", follow_redirects=False)
    assert redir.status_code == 301 and redir.headers["location"] == "/tools/entry"


def test_holidays_tool_api_cross_month_and_caveats(api):
    # Seed a cross-month 3-day holiday in JP to verify summary.months includes both start and end months.
    db.upsert_holidays(
        "JP",
        [
            {"date": "2027-01-31", "name": "Cross Month Break", "localName": "Cross Month Break", "global": True},
            {"date": "2027-02-01", "name": "Cross Month Break", "localName": "Cross Month Break", "global": True},
            {"date": "2027-02-02", "name": "Cross Month Break", "localName": "Cross Month Break", "global": True},
        ],
        state="has_events",
    )
    r1 = api.get("/api/tools/holidays", params={"lang": "ko"})
    r2 = api.get("/api/tools/holidays", params={"lang": "ko"})
    assert r1.status_code == 200 and r1.headers["x-tripwiki-cache"] == "MISS"
    assert r2.headers["x-tripwiki-cache"] == "HIT"
    data = r1.json()
    assert data["summary"]["total_countries"] == 24
    assert "2027-01" in data["summary"]["months"] and "2027-02" in data["summary"]["months"]
    by_code = {c["country_code"]: c for c in data["countries"]}
    assert by_code["MY"]["holiday_state"] == "unsupported"
    assert by_code["AE"]["caveat"] and by_code["ID"]["caveat"] and by_code["PH"]["caveat"]

    # Regional holidays must not merge across days with different city scopes.
    es_country = {
        "country_code": "ES",
        "country_ko": "스페인",
        "country_en": "Spain",
        "flag": "🇪🇸",
        "region": "유럽",
        "region_en": "Europe",
        "source": None,
        "cities": [{"id": "es-barcelona", "city_ko": "바르셀로나", "city_en": "Barcelona", "city_url": "/city/es-barcelona"}],
    }
    ev = country_events(
        es_country,
        [{"date": "2027-09-11", "name": "Diada", "localName": "Diada", "global": False, "counties": ["ES-CT"]}],
        date(2027, 1, 1),
        set(),
        lang="en",
    )
    assert len(ev) == 1 and "Catalonia" in (ev[0]["scope_note"] or "")

    en_doc = api.get("/tools/holidays", params={"lang": "en"})
    assert en_doc.status_code == 200 and "FAQPage" in en_doc.text and "Accept-Language" in en_doc.headers["vary"]
    redir = api.get("/tools/holidays/", follow_redirects=False)
    assert redir.status_code == 301 and redir.headers["location"] == "/tools/holidays"


@pytest.mark.parametrize("lang", ["ko", "en"])
def test_flight_ranking_and_city_snapshot_parity(api, lang):
    sitemap = api.get("/sitemap.xml").content
    for day in range(1, 8):
        _seed_fare("SEL", "FUK", "KRW", f"2026-12-0{day}", 240000 if day == 7 else 300000, 400000)
    _seed_fare("SEL", "DAD", "KRW", "2026-12-06", 480000, 400000, is_direct=False)
    params = {"lang": lang, "from": "KR"}
    data = api.get("/api/flights/ranking", params=params).json()
    html = api.get("/flights", params=params).text
    summary = data["summary"]
    assert summary["history_baseline_count"] == summary["annual_baseline_count"] == 1
    assert summary["direct_count"] == summary["stops_count"] == 1
    meta = data["page_meta"]
    page = meta["schema"]["@graph"][0]
    assert page["dateModified"] == data["observed_date"] == "2026-12-07"
    assert page["description"] == meta["description"] and data["observed_date"] in meta["description"]
    assert page["url"] == meta["canonical"] and page["url"].endswith("/flights")
    assert f'<title>{meta["title"]}</title>' in html
    assert f'<meta name="description" content="{escape(meta["description"])}">' in html
    schema = html.split('<script id="trip-schema" type="application/ld+json">')[1].split('</script>')[0]
    assert json.loads(schema) == meta["schema"]
    assert api.get("/sitemap.xml").content == sitemap
    assert data["freshness"]["schedule_label"] in html
    assert "Live Flight Fare Ranking" not in html and "평균 대비" not in html
    if lang == "en":
        assert "Flight Fare Ranking | 39 Direct-First Round-Trip Fares (Incl. Stops)" in meta["title"]
        assert "daily cached" in meta["description"] and "1 direct · 1 with stops" in html
    else:
        assert "직항 우선(경유 포함) 왕복 시세 비교" in meta["title"]
        assert "직항 우선(경유 포함)" in meta["description"] and "직항 1개 · 경유 1개" in html
    assert html.count('<li id="route-') == summary["total_routes"]
    for slug, ko_ref, en_ref, ko_stop, en_stop in [
        ("jp-fukuoka", "최근 7일 중앙값", "Last 7-day median", "직항", "Direct"),
        ("vn-danang", "연간 기준가(p75)", "Annual reference (p75)", "경유 포함", "1+ stop"),
    ]:
        price = next(r["price"] for r in data["routes"] if r["dest_id"] == slug)
        assert price == api.get("/api/trip", params={**params, "to": slug}).json()["flight_search"]["price"]
        assert price["baseline_label"] == (en_ref if lang == "en" else ko_ref)
        row = html.split(f'<li id="route-{slug}">')[1].split('</li>')[0]
        city = api.get(f"/city/{slug}", params=params).text
        assert price["status_label"] in city and f'{price["diff_pct"]:+}%' in row
        for value in (price["window_label"], price["baseline_label"], en_stop if lang == "en" else ko_stop,
                      f'<time datetime="{price["observed_date"]}">{price["observed_date"]}</time>'):
            assert value in row and value in city

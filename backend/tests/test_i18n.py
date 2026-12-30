"""Tests for KO/EN language negotiation, English content, multi-origin flight sync, and global monetization (#48)."""
from __future__ import annotations

import json
from pathlib import Path

from app import db, main, seo, sync_service
from app.city_guides_en import CITY_GUIDES_EN
from app.i18n import DEST_AIRPORTS_EN, DEST_ESSENTIALS_EN, ORIGIN_AIRPORTS_EN, resolve_lang
from app.seed_data import DESTINATION_MAP, ORIGIN_COUNTRIES

CONFIG_PATH = Path(__file__).resolve().parents[2] / "config" / "affiliates.json"


def test_resolve_lang_rules():
    # Default bare request preserves Korean for legacy tests/crawlers
    assert resolve_lang(None, None) == "ko"
    assert resolve_lang(None, "") == "ko"
    assert resolve_lang(None, "*") == "ko"

    # Korean system/browser languages -> ko
    assert resolve_lang(None, "ko") == "ko"
    assert resolve_lang(None, "ko-KR,ko;q=0.9,en-US;q=0.8") == "ko"
    assert resolve_lang(None, "en-US;q=0.7,ko-KR;q=0.9") == "ko"

    # Non-Korean system languages -> en (US, JP, FR, DE, etc.)
    assert resolve_lang(None, "en-US,en;q=0.9") == "en"
    assert resolve_lang(None, "en-GB,en;q=0.9,ko;q=0.5") == "en"
    assert resolve_lang(None, "ja-JP,ja;q=0.9") == "en"
    assert resolve_lang(None, "fr-FR,fr;q=0.9") == "en"

    # Explicit ?lang overrides Accept-Language
    assert resolve_lang("en", "ko-KR") == "en"
    assert resolve_lang("ko", "en-US") == "ko"


def test_all_40_cities_have_complete_english_guides_and_metadata():
    assert set(CITY_GUIDES_EN) == set(DESTINATION_MAP)
    assert set(DEST_ESSENTIALS_EN) == set(DESTINATION_MAP)
    assert set(DEST_AIRPORTS_EN) == set(DESTINATION_MAP)
    assert set(ORIGIN_AIRPORTS_EN) == {o["code"] for o in ORIGIN_COUNTRIES}
    for slug, guide in CITY_GUIDES_EN.items():
        assert guide["as_of"]
        assert len(guide["airport_transfers"]) >= 1
        assert len(guide["price_anchors"]) == 4
        assert len(guide["local_pitfalls"]) >= 2
        assert len(guide["faqs"]) == 3
        assert "·" not in str(guide), f"Middle dot found in EN guide for {slug}"


def test_bootstrap_english_hides_coupang_and_separates_cache(api, monkeypatch):
    monkeypatch.setattr(main, "CONFIG_PATH", CONFIG_PATH)

    ko_resp = api.get("/api/bootstrap", headers={"Accept-Language": "ko-KR,ko;q=0.9"})
    assert ko_resp.status_code == 200
    assert "Accept-Language" in ko_resp.headers.get("vary", "")
    ko = ko_resp.json()
    assert ko["lang"] == "ko"
    assert ko["monetization_mode"] == "kr_hybrid"
    assert ko["ads"]["coupang_banner"]["enabled"] is True
    assert ko["ads"]["coupang_disclosure"]

    en_resp = api.get("/api/bootstrap", headers={"Accept-Language": "en-US,en;q=0.9"})
    assert en_resp.status_code == 200
    assert en_resp.headers.get("x-tripwiki-cache") == "MISS"
    en = en_resp.json()
    assert en["lang"] == "en"
    assert en["monetization_mode"] == "global"
    assert en["ads"]["coupang_banner"]["enabled"] is False
    assert en["ads"]["coupang_disclosure"] == ""
    assert en["ads"]["travel_partners"] == []
    assert all(o.get("city_en") and o.get("currency_name_en") for o in en["origins"])
    assert all(d.get("region_en") for d in en["destinations"])

    en_cached = api.get("/api/bootstrap", headers={"Accept-Language": "ja-JP,ja;q=0.9"})
    assert en_cached.headers.get("x-tripwiki-cache") == "HIT"
    assert en_cached.json()["lang"] == "en"


def test_trip_english_monetization_replaces_coupang_with_global_partners(api, monkeypatch):
    monkeypatch.setattr(main, "CONFIG_PATH", CONFIG_PATH)

    # US visitor browsing Seoul -> Korea is an international destination, so Travelpayouts IS active!
    seoul_en = api.get("/api/trip", params={"to": "kr-seoul", "from": "US", "lang": "en"}).json()
    assert seoul_en["lang"] == "en"
    assert seoul_en["monetization_mode"] == "global"
    assert seoul_en["country_picks"] == []
    assert seoul_en["coupang_disclosure"] == ""
    assert seoul_en["recommended_gear"] == []  # Amazon tag not yet configured -> cleanly hidden
    assert {b["id"] for b in seoul_en["travel_brands"]} == {"klook", "airalo", "kiwitaxi", "aviasales"}
    assert any("Seoul" in b["title"] for b in seoul_en["travel_brands"])
    assert len(seoul_en["travel_partners"]) == 3
    assert all(p["network"] == "travelpayouts" for p in seoul_en["travel_partners"])
    assert "Travelpayouts" in seoul_en["travel_partners_disclosure"]
    assert "hl=en" in seoul_en["flight_search"]["google_flights_url"]
    assert "curr=USD" in seoul_en["flight_search"]["google_flights_url"]
    assert "Incheon" in seoul_en["city_guide"]["airport_transfers"][0]["airport"]

    # US visitor browsing New York -> domestic US, so outbound travel_brands suppressed
    nyc_en = api.get("/api/trip", params={"to": "us-newyork", "from": "US", "lang": "en"}).json()
    assert nyc_en["travel_brands"] == []
    assert nyc_en["travel_partners"] == []
    assert nyc_en["advisory"]["us_state"] == "not_applicable"


def test_amazon_associates_gear_auto_activates_when_tag_configured(api, tmp_path, monkeypatch):
    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    cfg["amazon_associate_tag"] = "tripwiki-20"
    cfg_path = tmp_path / "affiliates.json"
    cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
    monkeypatch.setattr(main, "CONFIG_PATH", cfg_path)

    tokyo_en = api.get("/api/trip", params={"to": "jp-tokyo", "from": "GB", "lang": "en"}).json()
    assert len(tokyo_en["recommended_gear"]) > 0
    assert all(
        g["url"].startswith("https://www.amazon.com/s?") and "tag=tripwiki-20" in g["url"]
        for g in tokyo_en["recommended_gear"]
    )
    assert "Amazon Associate" in tokyo_en["gear_disclosure"]
    # GB (Type G) -> JP (Type A/B) requires an adapter, so multi-adapter should be recommended
    assert any(g["id"] == "multi-adapter" for g in tokyo_en["recommended_gear"])


def test_ssr_english_documents_and_policies(api, tmp_path, monkeypatch):
    monkeypatch.setattr(main, "STATIC_DIR", tmp_path / "no-build")
    db.upsert_advisory(
        "JP",
        us_level=1,
        us_title="Japan - Level 1: Exercise Normal Precautions",
        us_updated_at="2026-12-01",
        us_link="https://travel.state.gov/content/travel/en/traveladvisories/traveladvisories/japan-travel-advisory.html",
    )

    home = api.get("/", headers={"Accept-Language": "en-US,en;q=0.9"})
    assert home.status_code == 200
    assert '<html lang="en">' in home.text
    assert 'content="en_US"' in home.text
    assert 'content="TripWiki"' in home.text
    assert '"inLanguage": "en"' in home.text
    assert "Accept-Language" in home.headers.get("vary", "")

    city = api.get("/city/jp-tokyo", headers={"Accept-Language": "en-US,en;q=0.9"})
    assert city.status_code == 200
    assert '<html lang="en">' in city.text
    assert "Tokyo Travel Briefing" in city.text
    assert "Japan - Level 1: Exercise Normal Precautions" in city.text
    assert "Narita International Airport (NRT)" in city.text
    assert "·" not in city.text

    for slug in seo.POLICIES:
        policy_api = api.get(f"/api/policies/{slug}", params={"lang": "en"})
        assert policy_api.status_code == 200
        assert policy_api.json()["page_meta"]["schema"]["@graph"][0]["inLanguage"] == "en"
        policy_html = api.get(f"/{slug}", headers={"Accept-Language": "en-US"})
        assert policy_html.status_code == 200
        assert '<html lang="en">' in policy_html.text


def test_multi_origin_flight_sync_config_and_db_schema(api, monkeypatch):
    monkeypatch.delenv("FLIGHT_SYNC_ORIGINS", raising=False)
    assert sync_service.flight_sync_origins() == ["KR", "US"]

    monkeypatch.setenv("FLIGHT_SYNC_ORIGINS", "KR, US, GB, INVALID, kr")
    assert sync_service.flight_sync_origins() == ["KR", "US", "GB"]

    # Verify DB schema migration & index exist
    with db.get_conn() as conn:
        sync_cols = {r["name"] for r in conn.execute("PRAGMA table_info(sync_logs)")}
        assert "flights_ok" in sync_cols and "flight_origins" in sync_cols
        indexes = {r["name"] for r in conn.execute("PRAGMA index_list(flight_price_history)")}
        assert "idx_flight_price_lookup" in indexes

    # Verify US->TYO USD snapshot formats cleanly in English
    monkeypatch.setenv("TRAVELPAYOUTS_API_TOKEN", "dummy-token")
    monkeypatch.setenv("TRAVELPAYOUTS_MARKER", "815074")
    db.upsert_flight_price_snapshot(
        "NYC",
        "TYO",
        "USD",
        "2026-12-05",
        {
            "min_price": 980,
            "median_price": 1150,
            "p25_price": 1050,
            "p75_price": 1120,
            "annual_p75_price": 1350,
            "window_label": "12~1월 출발, 2~5박 왕복",
            "sample_count": 30,
            "direct_min_price": 1100,
            "transfers": 0,
            "airline": "JL",
            "affiliate_path": "/search/NYC1512TYO22121?t=JL",
        },
    )
    en_trip = api.get("/api/trip", params={"to": "jp-tokyo", "from": "US", "lang": "en"}).json()
    price = en_trip["flight_search"]["price"]
    assert price["state"] == "available"
    assert price["currency"] == "USD"
    assert price["status"] == "low"
    assert price["status_label"] == "17% below annual ref"
    assert price["baseline_label"] == "Annual reference (p75)"
    assert "nights RT" in price["window_label"]

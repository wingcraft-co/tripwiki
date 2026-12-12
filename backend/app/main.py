"""FastAPI entrypoint for tripwiki.wingcraft.co."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import re
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Literal
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import FastAPI, Header, HTTPException, Query, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, PlainTextResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from . import db, seo
from .airports import DEST_AIRPORTS, flight_search
from .city_guides import get_city_guide
from .flight_prices import build_flight_price_view
from .holiday_supplements import merged_feed, source_note
from .holidays import city_holidays
from .i18n import (
    DEST_AIRPORTS_EN,
    REGION_EN,
    Lang,
    localize_advisory,
    localize_destination,
    localize_holiday_source,
    localize_origin,
    resolve_lang,
)
from .rate_limit import CooldownTracker, SlidingWindowRateLimiter
from .reliability import advisory_view, power_view
from .seed_data import DESTINATION_MAP, DESTINATIONS, ORIGIN_COUNTRIES, ORIGIN_MAP
from .sync_service import (
    is_db_stale,
    refresh_destination_weather,
    refresh_exchange_rates,
    sync_all_data,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
# httpx INFO logs full URLs, including the MOFA credential in query parameters.
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger("trip.app")

STATIC_DIR = Path(os.environ.get("TRIP_STATIC_DIR", "/app/static"))
CONFIG_PATH = Path(os.environ.get("TRIP_AFFILIATES_PATH", "/app/config/affiliates.json"))
SYNC_HOUR_KST = int(os.environ.get("SYNC_HOUR_KST", "6"))
SYNC_MINUTE_KST = int(os.environ.get("SYNC_MINUTE_KST", "30"))
KST = ZoneInfo("Asia/Seoul")

scheduler = AsyncIOScheduler(timezone="Asia/Seoul")
realtime_limiter = SlidingWindowRateLimiter()
realtime_cooldown = CooldownTracker()
_response_cache: dict[tuple[Any, ...], dict[str, Any]] = {}
_MAX_RESPONSE_CACHE_ITEMS = 512


def _stale_after_hours() -> float:
    try:
        return max(1.0, float(os.environ.get("CACHE_STALE_HOURS", "26")))
    except ValueError:
        return 26.0


def _realtime_rpm() -> int:
    try:
        return max(1, int(os.environ.get("REALTIME_REFRESH_RPM", "12")))
    except ValueError:
        return 12


def _realtime_client_rpm() -> int:
    try:
        return max(1, int(os.environ.get("REALTIME_CLIENT_RPM", "4")))
    except ValueError:
        return 4


def _realtime_cooldown_sec() -> int:
    try:
        return max(0, int(os.environ.get("REALTIME_COOLDOWN_SEC", "180")))
    except ValueError:
        return 180


def _affiliates_mtime_ns() -> int:
    try:
        return CONFIG_PATH.stat().st_mtime_ns
    except OSError:
        return 0


def _env_fingerprint() -> tuple[Any, ...]:
    return (
        bool(os.getenv("MOFA_API_KEY", "").strip()),
        bool(os.getenv("TRAVELPAYOUTS_API_TOKEN", "").strip()),
        os.getenv("TRAVELPAYOUTS_MARKER", "").strip(),
        os.getenv("PUBLIC_BASE_URL", "").strip(),
        os.getenv("GA4_MEASUREMENT_ID", "").strip(),
        os.getenv("CLARITY_PROJECT_ID", "").strip(),
        os.getenv("CACHE_STALE_HOURS", "26"),
        os.getenv("REALTIME_REFRESH_RPM", "12"),
        os.getenv("REALTIME_CLIENT_RPM", "4"),
        os.getenv("REALTIME_COOLDOWN_SEC", "180"),
    )


def _cache_key(endpoint: str, *parts: Any) -> tuple[Any, ...]:
    # 5-minute time bucket keeps cache hot all day while allowing stale flags to roll over promptly.
    return (
        str(db.DB_PATH),
        db.get_cache_version(),
        _affiliates_mtime_ns(),
        _env_fingerprint(),
        int(time.time() // 300),
        endpoint,
        *parts,
    )


def _cache_get(key: tuple[Any, ...]) -> dict[str, Any] | None:
    return _response_cache.get(key)


def _cache_set(key: tuple[Any, ...], payload: dict[str, Any]) -> None:
    if len(_response_cache) >= _MAX_RESPONSE_CACHE_ITEMS:
        _response_cache.clear()
    _response_cache[key] = payload


def clear_response_cache() -> None:
    _response_cache.clear()


def _format_kst(iso_str: str | None) -> str | None:
    if not iso_str:
        return None
    try:
        dt = datetime.fromisoformat(iso_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(KST).strftime("%Y-%m-%d %H:%M KST")
    except ValueError:
        return None


def _format_utc(iso_str: str | None) -> str | None:
    if not iso_str:
        return None
    try:
        dt = datetime.fromisoformat(iso_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    except ValueError:
        return None


def _schedule_label(lang: Lang = "ko") -> str:
    if lang == "en":
        utc_hour = (SYNC_HOUR_KST - 9) % 24
        return f"Daily at {utc_hour:02d}:{SYNC_MINUTE_KST:02d} UTC ({SYNC_HOUR_KST:02d}:{SYNC_MINUTE_KST:02d} KST)"
    return f"매일 오전 {SYNC_HOUR_KST:02d}:{SYNC_MINUTE_KST:02d} (KST)"


def _is_stale_iso(iso_str: str | None, max_hours: float | None = None) -> bool:
    if not iso_str:
        return False
    limit = _stale_after_hours() if max_hours is None else max_hours
    try:
        dt = datetime.fromisoformat(iso_str)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return (datetime.now(timezone.utc) - dt).total_seconds() > limit * 3600.0
    except ValueError:
        return False


def _freshness_entry(
    fetched_at: str | None,
    *,
    has_data: bool,
    force_stale: bool = False,
    fallback_label: str = "수집 대기 중",
    static_label: str | None = None,
    extra: dict[str, Any] | None = None,
    lang: Lang = "ko",
) -> dict[str, Any]:
    stamp = _format_utc(fetched_at) if lang == "en" else _format_kst(fetched_at)
    stale = bool(force_stale or (has_data and _is_stale_iso(fetched_at)))
    if has_data and stamp:
        source = "stale_cache" if stale else "daily_cache"
        if lang == "en":
            label = f"Cached snapshot ({stamp})" if stale else f"Updated {stamp}"
        else:
            label = f"이전 캐시 유지 ({stamp} 기준)" if stale else f"{stamp} 기준"
    elif has_data and static_label:
        source = "static_seed"
        label = static_label
        stale = False
    else:
        source = "unavailable"
        label = fallback_label
        stale = False
    out: dict[str, Any] = {
        "fetched_at": fetched_at,
        "is_stale": stale,
        "source": source,
        "label": label,
    }
    if extra:
        out.update(extra)
    return out


def _client_ip(request: Request) -> str:
    cf_ip = request.headers.get("cf-connecting-ip", "").strip()
    if cf_ip:
        return cf_ip
    xff = request.headers.get("x-forwarded-for", "").strip()
    if xff:
        return xff.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def load_affiliates_config() -> dict[str, Any]:
    if CONFIG_PATH.exists():
        try:
            return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        except Exception as exc:
            logger.warning("Failed to read affiliates config: %s", exc)
    return {
        "coupang_disclosure": "이 포스팅은 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.",
        "adsense_client": "",
        "adsense_slot": "",
        "travel_partners": [],
        "gear_items": [],
    }


GA4_ID_RE = re.compile(r"G-[A-Za-z0-9]{1,20}")
CLARITY_ID_RE = re.compile(r"[A-Za-z0-9]{1,24}")


def analytics_config() -> dict[str, str | None]:
    """GA4 / Microsoft Clarity IDs from .env, dropped unless they match the expected format."""
    ga4 = os.getenv("GA4_MEASUREMENT_ID", "").strip()
    clarity = os.getenv("CLARITY_PROJECT_ID", "").strip()
    return {
        "ga4_measurement_id": ga4 if GA4_ID_RE.fullmatch(ga4) else None,
        "clarity_project_id": clarity if CLARITY_ID_RE.fullmatch(clarity) else None,
    }


@asynccontextmanager
async def lifespan(_app: FastAPI):
    db.init_db()
    scheduler.add_job(
        sync_all_data,
        trigger=CronTrigger(
            hour=SYNC_HOUR_KST, minute=SYNC_MINUTE_KST, timezone="Asia/Seoul"
        ),
        kwargs={"trigger_type": "daily_morning"},
        id="daily_morning_sync",
        replace_existing=True,
    )
    scheduler.start()
    logger.info(
        "Daily morning sync scheduled at %02d:%02d KST",
        SYNC_HOUR_KST,
        SYNC_MINUTE_KST,
    )

    if is_db_stale(max_age_hours=18.0):
        logger.info("DB is empty or stale; launching initial background sync...")
        asyncio.create_task(sync_all_data(trigger_type="startup"))

    yield
    scheduler.shutdown(wait=False)


app = FastAPI(title=f"{seo.SITE_NAME} ({seo.SITE_ALT_NAME})", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health() -> dict[str, Any]:
    latest = db.get_latest_sync_log()
    return {
        "ok": True,
        "last_sync": latest.get("finished_at") if latest else None,
        "last_status": latest.get("status") if latest else "pending",
    }


@app.get("/api/bootstrap")
async def bootstrap(
    request: Request,
    response: Response,
    lang: str | None = Query(default=None, description="Display language (ko or en)"),
) -> dict[str, Any]:
    resolved_lang = resolve_lang(lang, request.headers.get("accept-language"))
    response.headers["Cache-Control"] = "public, max-age=60, s-maxage=600, stale-while-revalidate=3600"
    response.headers["Vary"] = "Accept-Language"
    cache_key = _cache_key("bootstrap", resolved_lang)
    cached = _cache_get(cache_key)
    if cached is not None:
        response.headers["X-TripWiki-Cache"] = "HIT"
        return cached

    weather_summary = db.get_all_weather_summary()
    latest = db.get_latest_sync_log()
    job = scheduler.get_job("daily_morning_sync")
    affiliates = load_affiliates_config()

    feeds = db.get_advisory_feeds()
    configured = bool(os.getenv("MOFA_API_KEY", "").strip())
    destinations_compact = []
    for d in DESTINATIONS:
        safety = advisory_view(d["country_code"], feeds, configured)
        w = weather_summary.get(d["id"], {})
        destinations_compact.append(
            {
                "id": d["id"],
                "country_code": d["country_code"],
                "country_name_ko": d["country_name_ko"],
                "country_name_en": d["country_name_en"],
                "city_name_ko": d["city_name_ko"],
                "city_name_en": d["city_name_en"],
                "flag": d["flag"],
                "region": d["region"],
                "region_en": REGION_EN.get(d["region"], d["region"]),
                "popular": d["popular"],
                "timezone": d["timezone"],
                "currency_code": d["currency_code"],
                "safety_level": safety["mofa_level"] or -1,  # unknown (never 0 = safe)
                "safety_label": safety["mofa_label"],
                "temp": w.get("temp"),
                "weather_code": w.get("weather_code"),
            }
        )

    is_en = resolved_lang == "en"
    coupang_banner = (
        {"enabled": False, "src": "", "height": 140}
        if is_en
        else affiliates.get("coupang_banner", {"enabled": False, "src": "", "height": 140})
    )

    payload = {
        "lang": resolved_lang,
        "monetization_mode": "global" if is_en else "kr_hybrid",
        "page_meta": seo.home_meta(resolved_lang),
        "origins": [localize_origin(o, resolved_lang) for o in ORIGIN_COUNTRIES],
        "destinations": destinations_compact,
        "sync": {
            "latest": latest,
            "next_run_at": job.next_run_time.isoformat() if job and job.next_run_time else None,
            "schedule_label": _schedule_label(resolved_lang),
            "cache_mode": "morning_cache",
        },
        "ads": {
            "coupang_disclosure": "" if is_en else affiliates.get("coupang_disclosure", ""),
            "coupang_banner": coupang_banner,
            "adsense_client": affiliates.get("adsense_client", ""),
            "adsense_slot": affiliates.get("adsense_slot", ""),
            "travel_partners": [] if is_en else affiliates.get("travel_partners", []),
        },
        "analytics": analytics_config(),
    }
    _cache_set(cache_key, payload)
    response.headers["X-TripWiki-Cache"] = "MISS"
    return payload


def _build_freshness(
    *,
    dest: dict[str, Any],
    weather: dict[str, Any] | None,
    fx_info: dict[str, Any] | None,
    holidays: dict[str, Any] | None,
    holidays_source: dict[str, Any] | None,
    holiday_state: str,
    flight_data: dict[str, Any] | None,
    advisory: dict[str, Any],
    latest_sync: dict[str, Any] | None,
    lang: Lang = "ko",
) -> dict[str, Any]:
    is_en = lang == "en"
    weather_meta = _freshness_entry(
        weather.get("fetched_at") if weather else None,
        has_data=bool(weather),
        fallback_label="Weather sync pending" if is_en else "날씨 수집 대기 중",
        lang=lang,
    )
    fx_meta = _freshness_entry(
        fx_info.get("fetched_at") if fx_info else None,
        has_data=bool(fx_info),
        fallback_label="FX sync pending" if is_en else "환율 수집 대기 중",
        extra={"provider_updated_at": fx_info.get("provider_updated_at") if fx_info else None},
        lang=lang,
    )
    holiday_static = (
        (f"Verified {holidays_source['verified_at']}" if is_en else f"공식 검수 {holidays_source['verified_at']} 기준")
        if holidays_source
        else None
    )
    holiday_meta = _freshness_entry(
        holidays.get("fetched_at") if holidays else None,
        has_data=holiday_state in ("has_events", "confirmed_empty"),
        fallback_label=(
            ("Holiday feed unsupported" if holiday_state == "unsupported" else "Holiday sync pending")
            if is_en
            else ("공휴일 미지원" if holiday_state == "unsupported" else "공휴일 수집 대기 중")
        ),
        static_label=holiday_static,
        lang=lang,
    )

    flight_price = (flight_data or {}).get("price") if flight_data else None
    if flight_price and flight_price.get("state") == "available":
        obs_date = flight_price.get("observed_date")
        fp_stale = bool(flight_price.get("is_stale"))
        fp_fetched = flight_price.get("fetched_at")
        fp_stamp = _format_utc(fp_fetched) if is_en else _format_kst(fp_fetched)
        if fp_stale:
            fp_label = f"Cached fare ({obs_date})" if is_en else f"이전 시세 캐시 ({obs_date} 기준)"
            fp_source = "stale_cache"
        else:
            if is_en:
                fp_label = f"Updated {fp_stamp}" if fp_stamp else f"As of {obs_date}"
            else:
                fp_label = f"{fp_stamp} 기준" if fp_stamp else f"{obs_date} 기준"
            fp_source = "daily_cache"
        flight_meta = {
            "fetched_at": fp_fetched,
            "observed_date": obs_date,
            "is_stale": fp_stale,
            "source": fp_source,
            "label": fp_label,
        }
    elif flight_price and flight_price.get("state") == "not_configured":
        flight_meta = {
            "fetched_at": None,
            "observed_date": None,
            "is_stale": False,
            "source": "not_configured",
            "label": "Fare API not configured" if is_en else "시세 API 미설정",
        }
    else:
        flight_meta = {
            "fetched_at": None,
            "observed_date": None,
            "is_stale": False,
            "source": "unavailable",
            "label": (
                ("No cached route fare" if flight_data else "Same city")
                if is_en
                else ("캐시된 노선 시세 없음" if flight_data else "동일 도시")
            ),
        }

    mofa_feed = advisory.get("mofa_feed") or {}
    mofa_last_good = mofa_feed.get("last_good_at")
    safety_review = dest.get("safety_review")
    if is_en and advisory.get("fetched_at"):
        advisory_meta = _freshness_entry(advisory.get("fetched_at"), has_data=True, lang=lang)
    elif advisory.get("mofa_state") in ("available", "regional", "no_records") and mofa_last_good:
        advisory_meta = _freshness_entry(mofa_last_good, has_data=True, lang=lang)
    elif mofa_last_good:
        advisory_meta = _freshness_entry(mofa_last_good, has_data=True, force_stale=True, lang=lang)
    elif safety_review and safety_review.get("verified_at"):
        advisory_meta = _freshness_entry(
            None,
            has_data=True,
            static_label=(f"Verified {safety_review['verified_at']}" if is_en else f"공식 검수 {safety_review['verified_at']} 기준"),
            lang=lang,
        )
    elif advisory.get("fetched_at"):
        advisory_meta = _freshness_entry(advisory.get("fetched_at"), has_data=True, lang=lang)
    else:
        advisory_meta = _freshness_entry(
            None,
            has_data=False,
            fallback_label="Check official source" if is_en else "공식 원문 확인 필요",
            lang=lang,
        )

    return {
        "mode": "morning_cache",
        "schedule_label": _schedule_label(lang),
        "last_sync_at": latest_sync.get("finished_at") if latest_sync else None,
        "items": {
            "weather": weather_meta,
            "fx": fx_meta,
            "holidays": holiday_meta,
            "flight_price": flight_meta,
            "advisory": advisory_meta,
        },
        "realtime_policy": {
            "rpm_limit": _realtime_rpm(),
            "client_rpm_limit": _realtime_client_rpm(),
            "cooldown_sec": _realtime_cooldown_sec(),
        },
    }


def _assemble_trip_briefing(dest: dict[str, Any], origin: dict[str, Any], lang: Lang = "ko") -> dict[str, Any]:
    is_en = lang == "en"
    loc_dest = localize_destination(dest, lang)
    loc_origin = localize_origin(origin, lang)
    weather = db.get_weather(dest["id"])
    code = dest["country_code"]
    us = db.get_advisory(code) if code not in ("US", "GU") else None
    advisory = localize_advisory(
        {
            "country_code": code,
            "fetched_at": None,
            "us_level": None,
            "us_title": None,
            "us_link": None,
            "us_updated_at": None,
            **(us or {}),
            "us_state": "not_applicable" if code in ("US", "GU") else "available" if us and us["us_level"] else "unavailable",
            **current_mofa(code),
        },
        lang,
    )
    holidays = db.get_holidays(dest["country_code"])
    holiday_list = city_holidays(dest, merged_feed(code, holidays["holidays"] if holidays else []))
    holiday_state = holidays["state"] if holidays else "unavailable"
    if holiday_list:
        # Official supplements can fill countries the feed does not support.
        holiday_state = "has_events"
    elif holiday_state == "has_events":
        # Country feed has entries, but none apply to this city from today on.
        holiday_state = "confirmed_empty"
    holidays_src = localize_holiday_source(source_note(code) if holiday_list else None, code, lang)
    fx_row = db.get_exchange_rates("USD")
    latest_sync = db.get_latest_sync_log()
    affiliates = load_affiliates_config()

    # Compute origin <-> destination exchange rate from USD base
    fx_info: dict[str, Any] | None = None
    if fx_row and fx_row.get("rates"):
        rates = fx_row["rates"]
        o_curr = loc_origin["currency_code"]
        d_curr = loc_dest["currency_code"]
        o_rate = rates.get(o_curr)
        d_rate = rates.get(d_curr)
        if o_rate and d_rate:
            # 1 dest currency in origin currency
            one_dest_in_origin = o_rate / d_rate
            unit = loc_dest.get("fx_unit", 1)
            if o_curr == d_curr:
                unit = 1
            fx_info = {
                "origin_currency": o_curr,
                "origin_symbol": loc_origin["currency_symbol"],
                "origin_name_ko": loc_origin["currency_name_ko"],
                "origin_name_en": loc_origin["currency_name_en"],
                "dest_currency": d_curr,
                "dest_symbol": loc_dest["currency_symbol"],
                "dest_name_ko": loc_dest["currency_name_ko"],
                "dest_name_en": loc_dest["currency_name_en"],
                "unit": unit,
                "unit_in_origin": round(one_dest_in_origin * unit, 2),
                "one_dest_in_origin": one_dest_in_origin,
                "one_origin_in_dest": d_rate / o_rate,
                "fetched_at": fx_row["fetched_at"],
                "provider_updated_at": fx_row["provider_updated_at"],
            }

    power = power_view(loc_origin, loc_dest)
    plug_compatible = power["pin_fit"] == "compatible"  # legacy, pin fit only
    flight = dest["flight_hours_from_kr"] if origin["code"] == "KR" else None
    flight_data = current_flight_search(dest, origin, lang=lang)

    # Smart context-aware gear recommendations (Coupang for KO, Amazon Associates when configured for EN)
    dynamic_tags = set(dest.get("gear_tags", [])) - {"adapter"}
    if not plug_compatible:
        dynamic_tags.add("adapter")
    if weather and weather.get("daily"):
        max_rain = max(
            (day.get("precip_prob") or 0 for day in weather["daily"][:3]),
            default=0,
        )
        max_uv = max(
            (day.get("uv_max") or 0 for day in weather["daily"][:3]),
            default=0,
        )
        if max_rain >= 45:
            dynamic_tags.add("umbrella")
        if max_uv >= 7:
            dynamic_tags.add("sun")

    gear_pool = resolve_global_gear(affiliates) if is_en else affiliates.get("gear_items", [])
    scored_gear: list[tuple[int, dict[str, Any]]] = []
    for item in gear_pool:
        if not str(item.get("url", "")).startswith("https://"):
            continue  # link pending in config/affiliates.json
        item_tags = set(item.get("tags", []))
        if "adapter" in item_tags and power["pin_fit"] != "adapter_needed":
            continue
        overlap = len(item_tags & dynamic_tags)
        priority = item.get("priority", 0)
        scored_gear.append((overlap * 10 + priority, item))
    scored_gear.sort(key=lambda x: x[0], reverse=True)
    recommended_gear = [item for _, item in scored_gear[:6]]

    country_picks = [] if is_en else resolve_country_picks(dest, affiliates)
    travel_brands = resolve_travel_brands(dest, affiliates, origin=origin, lang=lang)
    travel_brands_disclosure = (
        affiliates.get("travel_brands_disclosure_en", "")
        if is_en
        else affiliates.get("travel_brands_disclosure", "")
    )
    travel_partners = (
        resolve_global_partners(dest, affiliates, origin=origin)
        if is_en
        else affiliates.get("travel_partners", [])
    )
    travel_partners_disclosure = (
        travel_brands_disclosure if is_en else affiliates.get("coupang_disclosure", "")
    )
    gear_disclosure = (
        affiliates.get("amazon_disclosure_en", "")
        if is_en
        else affiliates.get("coupang_disclosure", "")
    )

    freshness = _build_freshness(
        dest=dest,
        weather=weather,
        fx_info=fx_info,
        holidays=holidays,
        holidays_source=holidays_src,
        holiday_state=holiday_state,
        flight_data=flight_data,
        advisory=advisory,
        latest_sync=latest_sync,
        lang=lang,
    )

    plug_notes = (
        {
            "compatible": "Plug pins match. Check your device label for voltage and frequency.",
            "partial": "Only some plug shapes overlap. Confirm your hotel socket type.",
            "adapter_needed": "A pin adapter is required for your origin plug. Note that pin adapters do not convert voltage.",
        }
        if is_en
        else {
            "compatible": "핀 규격 일치. 전압과 주파수는 기기 라벨을 확인하세요.",
            "partial": "일부 핀 규격만 겹칩니다. 숙소 소켓과 실제 플러그를 확인하세요.",
            "adapter_needed": "출발지 플러그에 핀 어댑터가 필요합니다. 변압 기능은 없습니다.",
        }
    )

    return {
        "lang": lang,
        "monetization_mode": "global" if is_en else "kr_hybrid",
        "page_meta": seo.city_meta(dest, lang=lang),
        "origin": loc_origin,
        "destination": {**loc_dest, "plug_note": plug_notes[power["pin_fit"]], "baseline_safety": {
            "level": advisory["mofa_level"] or -1, "label": advisory["mofa_label"],
            "summary": advisory["mofa_summary"] or ("Check official regional travel advisories" if is_en else "공식 지역별 경보 원문 확인"),
            "cautions": loc_dest["safety_notes"],
        }},
        **power,
        "flight_from_origin": flight,
        "flight_search": flight_data,
        "holidays_state": holiday_state,
        "plug_compatible": plug_compatible,
        "weather": weather,
        "fx": fx_info,
        "advisory": advisory,
        "holidays": holiday_list,
        "holidays_source": holidays_src,
        "city_guide": get_city_guide(dest["id"], lang),
        "recommended_gear": recommended_gear,
        "gear_disclosure": gear_disclosure,
        "country_picks": country_picks,
        "travel_brands": travel_brands,
        "travel_brands_disclosure": travel_brands_disclosure,
        "coupang_disclosure": "" if is_en else affiliates.get("coupang_disclosure", ""),
        "travel_partners": travel_partners,
        "travel_partners_disclosure": travel_partners_disclosure,
        "last_sync_at": latest_sync.get("finished_at") if latest_sync else None,
        "freshness": freshness,
    }


@app.get("/api/trip")
async def get_trip_briefing(
    request: Request,
    response: Response,
    to: str = Query("jp-tokyo", description="Destination ID"),
    from_code: str = Query("KR", alias="from", description="Origin country code"),
    lang: str | None = Query(default=None, description="Display language (ko or en)"),
) -> dict[str, Any]:
    resolved_lang = resolve_lang(lang, request.headers.get("accept-language"))
    response.headers["Cache-Control"] = "public, max-age=60, s-maxage=600, stale-while-revalidate=3600"
    response.headers["Vary"] = "Accept-Language"
    dest = DESTINATION_MAP.get(to)
    if not dest:
        raise HTTPException(status_code=404, detail="Unknown destination")

    origin = ORIGIN_MAP.get(from_code) or ORIGIN_MAP["KR"]
    cache_key = _cache_key("trip", dest["id"], origin["code"], resolved_lang)
    cached = _cache_get(cache_key)
    if cached is not None:
        response.headers["X-TripWiki-Cache"] = "HIT"
        return cached

    payload = _assemble_trip_briefing(dest, origin, lang=resolved_lang)
    _cache_set(cache_key, payload)
    response.headers["X-TripWiki-Cache"] = "MISS"
    return payload


@app.post("/api/trip/refresh")
async def refresh_trip_realtime(
    request: Request,
    response: Response,
    to: str = Query("jp-tokyo", description="Destination ID"),
    from_code: str = Query("KR", alias="from", description="Origin country code"),
    scope: Literal["weather", "fx", "all"] = Query("all", description="Realtime refresh target"),
    lang: str | None = Query(default=None, description="Display language (ko or en)"),
) -> dict[str, Any]:
    """On-demand realtime refresh guarded by RPM limits and per-target cooldown.

    Never fails with empty data: when rate-limited, cooling down, or upstream fails,
    always returns HTTP 200 with the latest cached briefing and explicit freshness metadata.
    """
    resolved_lang = resolve_lang(lang, request.headers.get("accept-language"))
    is_en = resolved_lang == "en"
    response.headers["Cache-Control"] = "no-store"
    dest = DESTINATION_MAP.get(to)
    if not dest:
        raise HTTPException(status_code=404, detail="Unknown destination")

    origin = ORIGIN_MAP.get(from_code) or ORIGIN_MAP["KR"]
    rpm_limit = _realtime_rpm()
    client_rpm_limit = _realtime_client_rpm()
    cooldown_sec = _realtime_cooldown_sec()

    targets = ["weather", "fx"] if scope == "all" else [scope]
    target_keys = {
        "weather": f"weather:{dest['id']}",
        "fx": "fx:USD",
    }

    eligible: list[str] = []
    cooldown_waits: list[int] = []
    for t in targets:
        ok, wait = realtime_cooldown.check(target_keys[t], cooldown_sec)
        if ok:
            eligible.append(t)
        else:
            cooldown_waits.append(wait)

    if not eligible:
        wait = min(cooldown_waits) if cooldown_waits else cooldown_sec
        briefing = _assemble_trip_briefing(dest, origin, lang=resolved_lang)
        return {
            "refresh": {
                "status": "cooldown",
                "scope": scope,
                "refreshed": [],
                "retry_after_sec": wait,
                "rpm_limit": rpm_limit,
                "client_rpm_limit": client_rpm_limit,
                "message": (
                    f"Showing freshly updated cache. Try again in about {wait}s."
                    if is_en
                    else f"방금 갱신된 최신 캐시를 표시 중입니다. 약 {wait}초 후 다시 확인할 수 있습니다."
                ),
            },
            "briefing": briefing,
        }

    client_ip = _client_ip(request)
    client_decision = realtime_limiter.allow(f"client:{client_ip}", client_rpm_limit)
    if not client_decision.allowed:
        briefing = _assemble_trip_briefing(dest, origin, lang=resolved_lang)
        return {
            "refresh": {
                "status": "rate_limited",
                "scope": scope,
                "refreshed": [],
                "retry_after_sec": client_decision.retry_after,
                "rpm_limit": rpm_limit,
                "client_rpm_limit": client_rpm_limit,
                "message": (
                    f"Too many live refresh requests ({client_rpm_limit}/min limit). Keeping cached data."
                    if is_en
                    else f"실시간 조회 요청이 많아 분당 제한({client_rpm_limit}회/분)이 적용되었습니다. 기존 캐시 데이터를 유지합니다."
                ),
            },
            "briefing": briefing,
        }

    global_decision = realtime_limiter.allow("global:realtime", rpm_limit)
    if not global_decision.allowed:
        briefing = _assemble_trip_briefing(dest, origin, lang=resolved_lang)
        return {
            "refresh": {
                "status": "rate_limited",
                "scope": scope,
                "refreshed": [],
                "retry_after_sec": global_decision.retry_after,
                "rpm_limit": rpm_limit,
                "client_rpm_limit": client_rpm_limit,
                "message": (
                    f"Global refresh rate limit ({rpm_limit}/min) active. Showing cached data."
                    if is_en
                    else f"실시간 조회 트래픽 보호({rpm_limit}회/분)로 기존 캐시 데이터를 표시합니다."
                ),
            },
            "briefing": briefing,
        }

    refreshed: list[str] = []
    for t in eligible:
        ok = False
        try:
            if t == "weather":
                ok = await refresh_destination_weather(dest)
            elif t == "fx":
                ok = await refresh_exchange_rates()
        except Exception as exc:
            logger.warning("Realtime refresh failed for %s (%s): %s", t, dest["id"], exc)
            ok = False
        if ok:
            realtime_cooldown.mark(target_keys[t])
            refreshed.append(t)

    briefing = _assemble_trip_briefing(dest, origin, lang=resolved_lang)
    if refreshed:
        if is_en:
            names = " and ".join({"weather": "weather", "fx": "exchange rate"}[t] for t in refreshed)
            message = f"Updated live {names} data."
        else:
            names = "와 ".join({"weather": "날씨", "fx": "환율"}[t] for t in refreshed)
            message = f"최신 {names} 데이터를 반영했습니다."
        status = "refreshed"
    else:
        status = "fallback_cache"
        message = (
            "Upstream temporarily delayed; showing the last valid cached snapshot."
            if is_en
            else "외부 데이터 일시 지연으로 마지막 정상 캐시 데이터를 유지합니다."
        )

    return {
        "refresh": {
            "status": status,
            "scope": scope,
            "refreshed": refreshed,
            "retry_after_sec": 0,
            "rpm_limit": rpm_limit,
            "client_rpm_limit": client_rpm_limit,
            "message": message,
        },
        "briefing": briefing,
    }


@app.get("/api/sync/status")
async def sync_status() -> dict[str, Any]:
    job = scheduler.get_job("daily_morning_sync")
    return {
        "latest": db.get_latest_sync_log(),
        "recent": db.get_recent_sync_logs(7),
        "next_run_at": job.next_run_time.isoformat() if job and job.next_run_time else None,
        "schedule_label": f"매일 오전 {SYNC_HOUR_KST:02d}:{SYNC_MINUTE_KST:02d} (KST)",
    }


@app.post("/api/admin/sync")
async def trigger_manual_sync(
    request: Request,
    x_sync_token: str | None = Header(default=None),
) -> dict[str, Any]:
    expected = os.environ.get("ADMIN_SYNC_TOKEN", "").strip()
    client_host = request.client.host if request.client else ""
    is_local = client_host in ("127.0.0.1", "::1", "localhost")

    if expected:
        if x_sync_token != expected:
            raise HTTPException(status_code=403, detail="Invalid sync token")
    elif not is_local:
        raise HTTPException(
            status_code=403,
            detail="Manual sync is restricted to localhost unless ADMIN_SYNC_TOKEN is set",
        )

    result = await sync_all_data(trigger_type="manual")
    return result


MAX_COUNTRY_PICKS = 3


def _origin_country_code(origin: dict[str, Any] | None) -> str:
    if not origin:
        return "KR"
    return str(origin.get("code", "KR")).split("-", 1)[0].upper()


def resolve_global_gear(affiliates: dict[str, Any]) -> list[dict[str, Any]]:
    """Amazon Associates / global travel gear catalog; auto-hides items until tag or direct URL is configured."""
    tag = str(affiliates.get("amazon_associate_tag", "")).strip()
    items: list[dict[str, Any]] = []
    for raw in affiliates.get("global_gear_items", []):
        url = str(raw.get("url", "")).strip()
        if not url.startswith("https://"):
            query = str(raw.get("amazon_query", "")).strip()
            if tag and query:
                url = f"https://www.amazon.com/s?{urlencode({'k': query, 'tag': tag})}"
            else:
                continue
        items.append({**raw, "url": url, "network": "amazon"})
    return items


def resolve_travel_brands(
    dest: dict[str, Any],
    affiliates: dict[str, Any],
    origin: dict[str, Any] | None = None,
    lang: Lang = "ko",
) -> list[dict[str, Any]]:
    """Travelpayouts brand cards for the destination; links come only from the account's Links tool."""
    if dest["country_code"] == _origin_country_code(origin):
        return []  # home country of the audience: no outbound travel booking offers
    if lang == "en":
        airport = (DEST_AIRPORTS_EN.get(dest["id"]) or {}).get("label", dest["city_name_en"])
        values = {"city": dest["city_name_en"], "country": dest["country_name_en"], "airport": airport}
    else:
        airport = (DEST_AIRPORTS.get(dest["id"]) or {}).get("label", dest["city_name_ko"])
        values = {"city": dest["city_name_ko"], "country": dest["country_name_ko"], "airport": airport}
    cards = []
    for brand in affiliates.get("travel_brands", []):
        url = str(brand.get("url", ""))
        if not url.startswith("https://"):
            continue
        badge = brand.get("badge_en" if lang == "en" else "badge") or brand.get("badge", "")
        title_tpl = brand.get("title_en" if lang == "en" else "title") or brand.get("title", "")
        desc_tpl = brand.get("description_en" if lang == "en" else "description") or brand.get("description", "")
        cta = brand.get("cta_en" if lang == "en" else "cta") or ("View" if lang == "en" else "보기")
        cards.append({
            "id": brand["id"],
            "brand": brand.get("brand", ""),
            "badge": badge,
            "title": title_tpl.format(**values),
            "description": desc_tpl.format(**values),
            "cta": cta,
            "url": url,
            "network": "travelpayouts",
        })
    return cards


def resolve_global_partners(
    dest: dict[str, Any],
    affiliates: dict[str, Any],
    origin: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Top-funnel global travel partners (Travelpayouts: Airalo eSIM, Klook, Kiwitaxi) replacing Coupang on EN pages."""
    brands = resolve_travel_brands(dest, affiliates, origin=origin, lang="en")
    priority_ids = ("airalo", "klook", "kiwitaxi")
    by_id = {b["id"]: b for b in brands}
    accent_map = {"airalo": "sky", "klook": "emerald", "kiwitaxi": "amber"}
    id_map = {"airalo": "esim", "klook": "tours", "kiwitaxi": "transfer"}
    out = []
    for bid in priority_ids:
        b = by_id.get(bid)
        if not b:
            continue
        out.append({
            "id": id_map[bid],
            "badge": b["badge"],
            "title": b["title"],
            "description": b["description"],
            "cta": b["cta"],
            "url": b["url"],
            "accent": accent_map[bid],
            "network": "travelpayouts",
        })
    return out


def resolve_country_picks(dest: dict[str, Any], affiliates: dict[str, Any]) -> list[dict[str, Any]]:
    """Country-specific must-have items (destination override, else country), only those with a live link."""
    config = affiliates.get("country_picks", {})
    picks = config.get(dest["id"]) or config.get(dest["country_code"]) or []
    catalog = {g["id"]: {"name": g.get("name"), "price_hint": g.get("price_hint"), "url": g.get("url")}
               for g in affiliates.get("gear_items", [])}
    catalog.update({p["id"]: {"name": p.get("title"), "price_hint": None, "url": p.get("url")}
                    for p in affiliates.get("travel_partners", [])})
    result = []
    for pick in picks:
        item = catalog.get(pick.get("item"))
        if not item or not str(item.get("url", "")).startswith("https://"):
            continue
        result.append({"id": pick["item"], "hook": pick["hook"], "why": pick["why"], **item})
        if len(result) >= MAX_COUNTRY_PICKS:
            break
    return result


def current_mofa(code: str) -> dict:
    return advisory_view(code, db.get_advisory_feeds(), bool(os.getenv("MOFA_API_KEY", "").strip()))


def current_flight_search(
    dest: dict[str, Any],
    origin: dict[str, Any],
    *,
    lang: Lang = "ko",
) -> dict[str, Any] | None:
    base = flight_search(dest, origin, lang=lang)
    if not base:
        return None
    currency = origin["currency_code"]
    history = db.get_flight_price_history(base["origin"]["code"], base["destination"]["code"], currency)
    price = build_flight_price_view(
        history,
        currency=currency,
        country_code=dest.get("country_code"),
        lang=lang,
    )
    return {
        **base,
        "price": price,
    }


@app.get("/api/policies/{slug}")
async def get_policy(
    slug: str,
    request: Request,
    response: Response,
    lang: str | None = Query(default=None, description="Display language (ko or en)"),
) -> dict:
    if slug not in seo.POLICIES:
        raise HTTPException(status_code=404, detail="Unknown policy")
    resolved_lang = resolve_lang(lang, request.headers.get("accept-language"))
    response.headers["Vary"] = "Accept-Language"
    return seo.policy_page(slug, lang=resolved_lang)


@app.api_route("/sitemap.xml", methods=["GET", "HEAD"], include_in_schema=False)
async def sitemap() -> Response:
    return Response(seo.sitemap_xml(), media_type="application/xml")


@app.api_route("/robots.txt", methods=["GET", "HEAD"], include_in_schema=False)
async def robots() -> PlainTextResponse:
    return PlainTextResponse(f"User-agent: *\nAllow: /\n\nSitemap: {seo.public_base_url()}/sitemap.xml\n")


@app.api_route("/llms.txt", methods=["GET", "HEAD"], include_in_schema=False)
async def llms() -> PlainTextResponse:
    return PlainTextResponse(seo.llms_text())


@app.api_route("/ads.txt", methods=["GET", "HEAD"], include_in_schema=False)
async def ads_txt() -> PlainTextResponse:
    content = os.getenv("ADS_TXT_CONTENT", "")
    return PlainTextResponse(content) if content.strip() else PlainTextResponse("Not found\n", status_code=404)


@app.api_route("/", methods=["GET", "HEAD"], include_in_schema=False)
def home_document(request: Request) -> HTMLResponse:
    lang = resolve_lang(request.query_params.get("lang"), request.headers.get("accept-language"))
    html = seo.render_html(STATIC_DIR, seo.home_meta(lang), seo.home_body(lang), lang=lang)
    return HTMLResponse(html, headers={"Vary": "Accept-Language"})


@app.api_route("/city/{dest_id}", methods=["GET", "HEAD"], include_in_schema=False)
@app.api_route("/city/{dest_id}/", methods=["GET", "HEAD"], include_in_schema=False)
def city_document(dest_id: str, request: Request) -> Response:
    dest = DESTINATION_MAP.get(dest_id.lower())
    if dest is None:
        raise HTTPException(status_code=404, detail="Unknown destination")
    canonical_path = seo.city_path(dest)
    if request.url.path != canonical_path:
        query = f"?{request.url.query}" if request.url.query else ""
        return RedirectResponse(canonical_path + query, status_code=301)
    lang = resolve_lang(request.query_params.get("lang"), request.headers.get("accept-language"))
    default_origin = ORIGIN_MAP["US"] if lang == "en" else ORIGIN_MAP["KR"]
    origin = ORIGIN_MAP.get(request.query_params.get("from"), default_origin)
    holidays_row = db.get_holidays(dest["country_code"])
    holiday_list = city_holidays(dest, merged_feed(dest["country_code"], holidays_row["holidays"] if holidays_row else []))
    code = dest["country_code"]
    us = db.get_advisory(code) if code not in ("US", "GU") else None
    advisory = {
        "country_code": code,
        "fetched_at": None,
        "us_level": None,
        "us_title": None,
        "us_link": None,
        "us_updated_at": None,
        **(us or {}),
        "us_state": "not_applicable" if code in ("US", "GU") else "available" if us and us["us_level"] else "unavailable",
        **current_mofa(code),
    }
    body = seo.city_body(
        dest,
        advisory,
        origin,
        holidays=holiday_list,
        flight=current_flight_search(dest, origin, lang=lang),
        lang=lang,
    )
    html = seo.render_html(STATIC_DIR, seo.city_meta(dest, lang=lang), body, lang=lang)
    return HTMLResponse(html, headers={"Vary": "Accept-Language"})


def policy_document(request: Request) -> HTMLResponse:
    lang = resolve_lang(request.query_params.get("lang"), request.headers.get("accept-language"))
    page = seo.policy_page(request.url.path.lstrip("/"), lang=lang)
    html = seo.render_html(STATIC_DIR, page["page_meta"], seo.policy_body(page, lang=lang), lang=lang)
    return HTMLResponse(html, headers={"Vary": "Accept-Language"})


for slug in seo.POLICIES:
    app.add_api_route(f"/{slug}", policy_document, methods=["GET", "HEAD"], include_in_schema=False)

@app.api_route("/favicon.svg", methods=["GET", "HEAD"], include_in_schema=False)
def favicon() -> FileResponse:
    path = STATIC_DIR / "favicon.svg"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Icon not built")
    return FileResponse(path, media_type="image/svg+xml")


# Only registered documents and built assets are public, not an arbitrary SPA fallback.
assets_dir = STATIC_DIR / "assets"
if assets_dir.is_dir():
    app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

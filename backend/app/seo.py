"""Public document metadata and no-JS content, backed by the briefing's seed data."""

from __future__ import annotations

import json
import os
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree.ElementTree import Element, SubElement, tostring

from .city_guides import get_city_guide
from .entry_rules import ENTRY_FAQS, ENTRY_FAQS_EN
from .flight_prices import round_display_fare
from .holidays import HOLIDAY_FAQS, HOLIDAY_FAQS_EN
from .i18n import POLICIES_EN, US_ADVISORIES_URL, localize_advisory, localize_destination, localize_origin
from .reliability import power_view
from .seed_data import DESTINATIONS

SITE_NAME = "트립위키"
SITE_ALT_NAME = "TripWiki"
# Initial editorial assembly of these public city documents (not a fact verification date).
CITY_DOCUMENT_REVISION = "2026-11-28"
MOFA_URL = "https://www.0404.go.kr/ntnSafetyInfo/list"
ISSUES_URL = "https://github.com/wingcraft-co/tripwiki/issues"
SOURCES = (
    ("Open-Meteo — 날씨 및 대기질", "https://open-meteo.com/"),
    ("ExchangeRate-API — 환율", "https://www.exchangerate-api.com/"),
    ("외교부 0404 — 여행경보 및 특별여행주의보", MOFA_URL),
    ("U.S. State Department — 미국 국무부 해외여행 경보", "https://travel.state.gov/content/travel/en/traveladvisories/traveladvisories.html"),
    ("Nager.Date — 현지 공휴일", "https://date.nager.at/"),
    ("Travelpayouts (Aviasales) — 항공권 참고 시세", "https://www.travelpayouts.com/"),
)


def section(heading, text, *links):
    return {"heading": heading, "text": text, "links": links}


# Render from these same sections in the initial HTML and on in-app navigation.
POLICIES = {
    "about": {
        "heading": "서비스 소개",
        "description": f"{SITE_NAME} 서비스의 목적, 여행 정보 편집 기준과 문의 방법을 안내합니다.",
        "sections": (
            section("무엇을 제공하나요?", f"{SITE_NAME}({SITE_ALT_NAME})는 출발지와 여행지의 시차, 날씨, 환율, 전압, 입국 절차, 여행경보를 한곳에서 비교하는 한국어 여행 준비 도구입니다."),
            section("편집 기준", "자동 수집 데이터와 사람이 원문을 대조한 정보를 구분합니다. 입국 안내는 적용 여권과 방문 목적을 확인하고, 일부 지역에 적용되는 여행경보를 도시 전체 경보로 단정하지 않습니다.", ("출처와 갱신 기준", "/sources")),
            section("문의 및 정정", "서비스 오류나 정보 정정은 프로젝트 문의 경로를 이용해 주세요. 도시 URL, 해당 항목, 확인한 공식 원문을 알려주시면 검토에 도움이 됩니다. 게시물이 공개될 수 있으므로 여권 번호, 연락처, 예약 정보는 올리지 마세요.", ("프로젝트 이슈 및 문의 (GitHub)", ISSUES_URL)),
        ),
    },
    "sources": {
        "heading": "데이터 출처와 갱신 기준",
        "description": f"{SITE_NAME}의 날씨, 환율, 경보, 공휴일 출처와 갱신 시각, 검수일의 차이, 오류 정정 방법을 안내합니다.",
        "sections": (
            section("데이터 제공 기관", "날씨와 예보, 환율, 공휴일, 여행경보는 아래 기관에서 수집합니다. 국가별 입국 조건과 원문 링크는 도시별 브리핑을 참고하세요. 외교부 경보 자동 수집은 키가 설정된 경우 사용하며, 미국 국무부 경보와 별도로 표시합니다.", *SOURCES),
            section("수집 시각과 편집 검수일", "자동 수집은 기본 매일 오전 6시 30분(한국 시간)에 1회 실행하며, 이후 일반 조회에는 저장된 캐시 데이터를 우선 제공합니다. 실시간 재조회가 필요한 경우에도 분당 요청 수(RPM) 제한과 대상별 쿨다운으로 외부 API 오동작을 방지하며, 제한 초과나 일시 장애 시에는 마지막 정상 캐시 데이터를 기준 시각과 함께 표시합니다. 공급자가 제공한 기준 시각과 서버 수집 시각은 다를 수 있습니다. 편집 검수일은 특정 항목의 원문을 대조한 날짜로, 발효일이나 전체 DB 갱신일이 아닙니다. 미검수, 미지원, 조회 실패는 확인 완료로 처리하지 않습니다."),
            section("잘못된 정보가 있나요?", "도시 URL, 수정할 문장, 확인 날짜와 공식 근거를 제보해 주세요. 입국과 경보처럼 여행에 바로 영향을 주는 정보는 여행 전에 공식 기관의 최신 안내를 먼저 확인하세요.", ("프로젝트 이슈 및 정정 제보 (GitHub)", ISSUES_URL)),
        ),
    },
    "privacy": {
        "heading": "개인정보처리방침",
        "description": f"{SITE_NAME}의 브라우저 저장 항목과 서버 요청, 방문 통계, 제휴 링크와 제휴 스크립트, 광고 쿠키에 관한 안내입니다.",
        "sections": (
            section("이 브라우저에 저장하는 정보", "출발국, 선택한 여행지, 즐겨찾기, 도시별 체크리스트(직접 작성한 항목과 체크 상태 포함)를 브라우저 localStorage에 저장합니다. 다른 기기로 동기화하지 않으며 브라우저 설정에서 이 사이트의 저장 데이터를 삭제할 수 있습니다."),
            section("서버 요청과 개인정보", "회원가입이나 개인정보 입력 양식을 제공하지 않으며, 이름, 이메일, 여권정보를 서비스 서버에 수집하거나 저장하지 않습니다. 즐겨찾기, 체크리스트와 화면에서 선택한 여권 발급국은 서버에 보내지 않습니다. 브리핑을 조회할 때는 도시 ID와 출발국 코드가 요청에 포함됩니다. 통신 및 보안, 장애 대응 과정의 접속 로그에는 IP 주소 등 기술 정보가 남을 수 있습니다."),
            section("방문 통계와 이용 분석", "서비스를 개선하기 위해 Google Analytics 4와 Microsoft Clarity를 사용합니다. 두 도구는 쿠키나 유사 기술로 방문한 페이지, 클릭과 스크롤 같은 이용 행태, 기기와 브라우저 정보, 대략적인 지역을 수집하며, Clarity는 화면 이용 과정을 재구성한 세션 기록을 만들 수 있습니다. 이름이나 이메일 같은 개인정보는 보내지 않고, 직접 작성한 체크리스트 항목은 Clarity 기록에서 가립니다. 브라우저의 쿠키 설정에서 저장을 거부할 수 있습니다.", ("Google 애널리틱스 개인정보 보호", "https://support.google.com/analytics/answer/6004245?hl=ko"), ("Microsoft 개인정보처리방침", "https://www.microsoft.com/ko-kr/privacy/privacystatement")),
            section("Travelpayouts 제휴 스크립트", "여행 서비스 제휴를 위해 모든 페이지에서 Travelpayouts(Go Travel Un Limited)가 제공하는 Drive 스크립트를 불러옵니다. 이 스크립트는 페이지의 일부 여행 서비스 링크(항공, 숙소, 투어 등)를 제휴 링크로 바꾸거나 관련 여행 상품을 표시할 수 있으며, 이를 위해 Travelpayouts와 해당 여행 서비스가 브라우저 정보, 방문 및 클릭 내역을 처리하거나 쿠키를 사용할 수 있습니다. 브라우저의 쿠키 설정과 추적 차단 기능으로 제한할 수 있습니다.", ("Travelpayouts 개인정보처리방침", "https://support.travelpayouts.com/hc/en-us/articles/4408491722898-Privacy-Policy")),
            section("제휴 서비스와 광고 쿠키", "준비물의 제휴 링크를 열면 제휴사가 브라우저 정보와 이용 내역을 자체 방침에 따라 처리하거나 쿠키를 사용할 수 있습니다. 향후 Google 광고를 표시하면 Google 및 광고 파트너가 광고 게재, 측정, 맞춤 설정을 위해 쿠키나 유사 식별자를 사용할 수 있습니다. 광고 활성화 전 적용되는 동의 및 선택 절차를 제공하며, 브라우저의 쿠키 설정과 Google 광고 설정에서 선택을 변경할 수 있습니다.", ("Google 광고에 관한 개인정보 안내", "https://policies.google.com/technologies/ads?hl=ko"), ("Google 광고 설정", "https://myadcenter.google.com/")),
            section("문의", "일반적인 개인정보 처리 문의 방법은 서비스 소개를 참고하세요. 외부 문의 게시물에 개인정보를 포함하지 마세요.", ("문의 방법", "/about")),
        ),
    },
    "terms": {
        "heading": "이용조건 및 제휴 안내",
        "description": f"{SITE_NAME}의 이용조건, 여행 정보의 한계와 쿠팡 파트너스, 여행 서비스 제휴 수수료 고지 원칙입니다.",
        "sections": (
            section("참고용 여행 정보", "이 서비스는 여행 준비를 돕는 참고자료이며 법률이나 의료 조언, 입국 가능 여부에 관한 공식 판정이 아닙니다. 여권 종류, 방문 목적, 체류 기간, 경유지에 따라 조건이 달라질 수 있습니다."),
            section("최종 확인과 이용 범위", "정보는 변경되거나 갱신이 늦을 수 있고, 환율은 결제와 환전 수수료를 반영하지 않습니다. 신청, 결제, 출발 전에는 관련 정부 기관, 대사관, 항공사 등 최종 권한이 있는 곳의 최신 원문을 확인하세요. 정상적인 서비스 이용을 방해하거나 출처를 오인시키는 방식으로 정보를 사용하지 마세요.", ("데이터 출처 확인", "/sources")),
            section("쿠팡 파트너스와 광고", "쿠팡 파트너스 활동의 일환으로 제휴 링크를 통한 구매가 이루어지면 일정액의 수수료를 제공받을 수 있습니다. 대가성 제휴는 이용자가 쉽게 알아볼 수 있게 표시하며, 상품의 가격, 배송, 거래 조건은 판매처에서 확인해야 합니다."),
            section("여행 서비스 제휴 (Travelpayouts)", "항공, 숙소, 투어 등 일부 여행 서비스 링크는 Travelpayouts 제휴 링크로 연결될 수 있으며, 이를 통해 예약이 이루어지면 일정액의 수수료를 제공받을 수 있습니다. 가격, 예약, 환불 조건은 각 여행 서비스에서 확인해야 합니다."),
        ),
    },
}


def public_base_url() -> str:
    return (os.getenv("PUBLIC_BASE_URL", "").strip() or "https://tripwiki.wingcraft.co").rstrip("/")


def city_path(dest: dict) -> str:
    return f"/city/{dest['id']}"


def city_lastmod(dest: dict) -> str:
    # Do not stamp every page with today's date or the success of an unrelated sync.
    dates = [fact["verified_at"] for fact in (dest["entry_requirements"], dest["safety_review"])
             if fact and fact.get("verified_at")]
    return max([CITY_DOCUMENT_REVISION, *dates])


def page_meta(title, description, path, schema_builder, *, og_type="website") -> dict:
    base = public_base_url()
    url = base + path
    return {"path": path, "title": title, "description": description, "canonical": url,
            "og_type": og_type, "schema": {"@context": "https://schema.org", "@graph": schema_builder(base, url)}}


def home_meta(lang: str = "ko") -> dict:
    if lang == "en":
        return page_meta(
            f"{SITE_ALT_NAME} — Time Difference, Weather, FX, Plugs & Travel Briefings",
            f"Compare time difference, 7-day weather, exchange rates, power plugs, public holidays, and travel advisories across {len(DESTINATIONS)} global destinations.",
            "/",
            lambda _, url: [{"@type": "WebSite", "name": SITE_ALT_NAME, "alternateName": SITE_NAME, "url": url, "inLanguage": "en"}],
        )
    return page_meta(
        f"{SITE_NAME} ({SITE_ALT_NAME}) — 여행지 시차, 날씨, 환율, 입국 정보",
        f"{len(DESTINATIONS)}개 여행지의 시차, 날씨, 전압, 입국 준비와 여행경보를 확인하세요. 출발지와 여행지를 선택해 한곳에서 비교할 수 있습니다.",
        "/", lambda _, url: [{"@type": "WebSite", "name": SITE_NAME, "alternateName": SITE_ALT_NAME, "url": url, "inLanguage": "ko"}],
    )


FLIGHTS_PATH = "/flights"
FLIGHTS_DIRECT_LINK_CITY_IDS = frozenset({"ae-dubai", "jp-okinawa", "vn-phuquoc"})


def flights_direct_link_href(dest_id: str, origin_code: str) -> str | None:
    if origin_code == "KR" and dest_id in FLIGHTS_DIRECT_LINK_CITY_IDS:
        return f"{FLIGHTS_PATH}#route-{dest_id}"
    return None
VOLTAGE_TOOL_PATH = "/tools/voltage"
ENTRY_TOOL_PATH = "/tools/entry"
HOLIDAYS_TOOL_PATH = "/tools/holidays"

VOLTAGE_TOOL_NAME = "국가별 전압·돼지코 어댑터 판정기"
VOLTAGE_TOOL_NAME_EN = "Global Voltage & Plug Adapter Checker"
ENTRY_TOOL_NAME = "한국 여권 무비자·전자입국신고서 비교"
ENTRY_TOOL_NAME_EN = "Visa-Free & Digital Arrival Card Guide"
HOLIDAYS_NAME = "해외여행 현지 주요 연휴 캘린더"
HOLIDAYS_NAME_EN = "Global Public Holidays & Trip Overlap Checker"

VOLTAGE_FAQS = [
    {"question": "돼지코(어댑터)와 변압기는 무엇이 다른가요?",
     "answer": "돼지코는 플러그 모양만 바꾸며 전압이나 주파수는 바꾸지 않습니다. 변압기는 전압을 바꿉니다. 꽂히는지와 별개로 기기의 입력 전압(V)과 주파수(Hz)가 현지 전원에 맞는지 확인하세요."},
    {"question": "한국 220V 드라이기·고데기를 일본(100V)·미국(120V)에서 써도 되나요?",
     "answer": "220V 전용이면 돼지코만 끼워 사용하지 마세요. 입력 라벨이 100–240V, 50/60Hz라면 현지 전원을 지원합니다. 전압 선택 스위치가 있다면 연결 전에 제조사 지침에 맞게 설정하고, 어댑터 허용 전류·전력도 확인하세요. 고출력 기기는 숙소 비치 제품이 대안입니다."},
    {"question": "유럽 C타입 콘센트에 한국 F타입 플러그가 그대로 꽂히나요?",
     "answer": "항상 맞지는 않습니다. 가는 C형 핀 전용 콘센트에는 더 굵은 F형 핀이 들어가지 않을 수 있고, C형 콘센트는 접지를 제공하지 않습니다. 억지로 꽂지 말고 접지가 필요한 기기는 접지를 유지하는 콘센트와 어댑터를 사용하세요."},
    {"question": "일본 도쿄(50Hz)와 오사카(60Hz)의 주파수 차이는 신경 써야 하나요?",
     "answer": "두 도시는 모두 100V지만 도쿄는 50Hz, 오사카는 60Hz입니다. 입력 라벨에 50/60Hz와 100V가 모두 포함된 기기는 두 곳의 전원을 지원합니다. 한 주파수 전용인 모터·타이머 기기는 제조사 안내를 확인하세요."},
]
VOLTAGE_FAQS_EN = [
    {"question": "What is the difference between a plug adapter and a voltage converter?",
     "answer": "A plug adapter only changes the pin shape and never converts voltage or frequency. Always check your device label for input voltage (V) and frequency (Hz)."},
    {"question": "Can I use a single-voltage hair dryer or curling iron abroad with an adapter?",
     "answer": "No. Unless the label says 100–240V (dual voltage), plugging a single-voltage heating appliance into a different voltage grid can damage it or cause a hazard."},
    {"question": "Does Japan have different power frequencies in Tokyo and Osaka?",
     "answer": "Yes. Both use 100V, but eastern Japan (Tokyo) runs on 50Hz while western Japan (Osaka) runs on 60Hz. Modern 100–240V 50/60Hz chargers work in both."},
    {"question": "Do Type C and Type F sockets always fit each other in Europe?",
     "answer": "Not always. Narrow ungrounded Type C sockets may not accept thicker Type F pins, and they do not provide grounding. Check before forcing a plug."},
]


def _format_fare(value: int | None, currency: str, lang: str = "ko") -> str:
    if value is None:
        return "No cached fare" if lang == "en" else "시세 미확인"
    if currency == "KRW" and lang == "ko":
        return f"약 {value:,}원"
    if currency == "USD":
        return f"approx. ${value:,}" if lang == "en" else f"약 ${value:,}"
    return f"approx. {value:,} {currency}" if lang == "en" else f"약 {value:,} {currency}"


def flights_meta(routes=None, lang: str = "ko", *, observed_date=None, summary=None) -> dict:
    if routes is None:
        routes = [
            {"city_ko": d["city_name_ko"], "city_en": d["city_name_en"], "city_url": city_path(d)}
            for d in sorted(DESTINATIONS, key=lambda d: d["city_name_en" if lang == "en" else "city_name_ko"])
            if d["id"] != ("us-newyork" if lang == "en" else "kr-seoul")
        ]
    count = len(routes)
    en = lang == "en"
    if en:
        name = "Flight Fare Ranking"
        title = f"{name} | {count} Direct-First Round-Trip Fares (Incl. Stops) — {SITE_ALT_NAME}"
        description = ("Compare daily cached, direct-first (including stops) round-trip fares against each "
                       "route's recent median or annual p75 reference.")
        if observed_date:
            description += f" Latest observation: {observed_date}."
    else:
        name = "지금 싼 해외 항공권 순위"
        title = f"{name} | {count}개 도시 직항 우선(경유 포함) 왕복 시세 비교 — {SITE_NAME}"
        description = "매일 수집한 직항 우선(경유 포함) 왕복 시세를 노선별 최근 이력 중앙값 또는 연간 기준가(p75)와 비교하세요."
        if observed_date:
            description += f" 최근 관측일: {observed_date}."
    if summary and summary.get("available_count"):
        direct, stops = summary["direct_count"], summary["stops_count"]
        description += f" {direct} direct, {stops} with stops." if en else f" 직항 {direct}개 · 경유 {stops}개."

    def schema(base, url):
        page = {"@type": "CollectionPage", "url": url, "name": name, "inLanguage": lang,
                "description": description, "mainEntity": {"@id": url + "#routes"}}
        if observed_date:
            page["dateModified"] = observed_date
        return [
            page,
            {"@type": "ItemList", "@id": url + "#routes", "numberOfItems": count,
             "itemListElement": [{"@type": "ListItem", "position": i,
                                  "name": (r.get("city_en") if en else None) or r["city_ko"],
                                  "url": base + r["city_url"]} for i, r in enumerate(routes, 1)]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home" if en else "홈", "item": base + "/"},
                {"@type": "ListItem", "position": 2, "name": name, "item": url}]},
        ]
    return page_meta(title, description, FLIGHTS_PATH, schema)


def voltage_tool_meta(lang: str = "ko") -> dict:
    if lang == "en":
        def schema_en(base, url):
            return [
                {"@type": "WebPage", "name": VOLTAGE_TOOL_NAME_EN, "url": url, "inLanguage": "en"},
                {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
                    {"@type": "Question", "name": qa["question"], "acceptedAnswer": {
                        "@type": "Answer", "text": qa["answer"]}} for qa in VOLTAGE_FAQS_EN]},
                {"@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": base + "/"},
                    {"@type": "ListItem", "position": 2, "name": VOLTAGE_TOOL_NAME_EN, "item": url}]},
            ]
        return page_meta(
            f"{VOLTAGE_TOOL_NAME_EN} | 40 Cities Power Guide — {SITE_ALT_NAME}",
            "Check plug pin compatibility, voltage, and frequency (50Hz/60Hz) from your home country across global destinations.",
            VOLTAGE_TOOL_PATH,
            schema_en,
        )
    def schema(base, url):
        return [
            {"@type": "WebPage", "name": VOLTAGE_TOOL_NAME, "url": url, "inLanguage": "ko"},
            {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
                {"@type": "Question", "name": qa["question"], "acceptedAnswer": {
                    "@type": "Answer", "text": qa["answer"]}} for qa in VOLTAGE_FAQS]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "홈", "item": base + "/"},
                {"@type": "ListItem", "position": 2, "name": VOLTAGE_TOOL_NAME, "item": url}]},
        ]
    return page_meta(
        f"{VOLTAGE_TOOL_NAME} | 24개국 39개 도시 플러그 총정리 — {SITE_NAME}",
        "한국 출발 기준 24개국 39개 도시의 전압·주파수·플러그를 비교하세요. 출발국을 바꾸면 핀 어댑터 필요 여부와 기기 입력 전압 확인 사항을 다시 판정합니다.",
        VOLTAGE_TOOL_PATH,
        schema,
    )


def entry_tool_meta(lang: str = "ko") -> dict:
    if lang == "en":
        def schema_en(base, url):
            return [
                {"@type": "WebPage", "url": url, "name": ENTRY_TOOL_NAME_EN, "inLanguage": "en"},
                {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
                    {"@type": "Question", "name": qa["question"], "acceptedAnswer": {
                        "@type": "Answer", "text": qa["answer"]}} for qa in ENTRY_FAQS_EN]},
                {"@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": base + "/"},
                    {"@type": "ListItem", "position": 2, "name": ENTRY_TOOL_NAME_EN, "item": url}]},
            ]
        return page_meta(
            f"{ENTRY_TOOL_NAME_EN} | Official Portals for 24 Destinations — {SITE_ALT_NAME}",
            "Compare digital arrival cards, eTA/ESTA portals, and official immigration links across 24 destinations.",
            ENTRY_TOOL_PATH,
            schema_en,
        )
    def schema(base, url):
        return [
            {"@type": "WebPage", "url": url, "name": ENTRY_TOOL_NAME, "inLanguage": "ko"},
            {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
                {"@type": "Question", "name": qa["question"], "acceptedAnswer": {
                    "@type": "Answer", "text": qa["answer"]}} for qa in ENTRY_FAQS]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "홈", "item": base + "/"},
                {"@type": "ListItem", "position": 2, "name": ENTRY_TOOL_NAME, "item": url}]},
        ]
    return page_meta(
        f"{ENTRY_TOOL_NAME} | 24개국 TDAC·TWAC·ESTA 총정리 — {SITE_NAME}",
        "대한민국 일반여권 단기 관광 기준으로 24개 국가와 지역의 무비자 체류 조건, 전자신고 비용, 제출 시기와 검수일을 비교하고 공식 신청처를 확인하세요.",
        ENTRY_TOOL_PATH,
        schema,
    )


def holidays_tool_meta(lang: str = "ko") -> dict:
    if lang == "en":
        def schema_en(base, url):
            return [
                {"@type": "WebPage", "name": HOLIDAYS_NAME_EN, "url": url, "inLanguage": "en"},
                {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
                    {"@type": "Question", "name": qa["question"], "acceptedAnswer": {
                        "@type": "Answer", "text": qa["answer"]}} for qa in HOLIDAY_FAQS_EN]},
                {"@type": "BreadcrumbList", "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": base + "/"},
                    {"@type": "ListItem", "position": 2, "name": HOLIDAYS_NAME_EN, "item": url}]},
            ]
        return page_meta(
            f"{HOLIDAYS_NAME_EN} | 24 Destinations Calendar — {SITE_ALT_NAME}",
            "Check upcoming public holidays, 3+ day breaks, and regional closures across 24 destinations against your travel dates.",
            HOLIDAYS_TOOL_PATH,
            schema_en,
        )
    def schema(base, url):
        return [
            {"@type": "WebPage", "name": HOLIDAYS_NAME, "url": url, "inLanguage": "ko"},
            {"@type": "FAQPage", "@id": url + "#faq", "mainEntity": [
                {"@type": "Question", "name": qa["question"], "acceptedAnswer": {
                    "@type": "Answer", "text": qa["answer"]}} for qa in HOLIDAY_FAQS]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "홈", "item": base + "/"},
                {"@type": "ListItem", "position": 2, "name": HOLIDAYS_NAME, "item": url}]},
        ]
    return page_meta(
        f"{HOLIDAYS_NAME} | 24개국 춘절·뗏·송끄란·골든위크 총정리 — {SITE_NAME}",
        "여행 일정과 겹치는 현지 연휴를 월별로 확인하세요. 24개 국가·지역의 도시별 적용 범위, 3일 이상 이어지는 휴일, 예정일과 공식 보강 출처를 안내합니다.",
        HOLIDAYS_TOOL_PATH,
        schema,
    )


def city_meta(dest: dict, lang: str = "ko") -> dict:
    if lang == "en":
        city = dest["city_name_en"]
        country = dest["country_name_en"]
        def schema_en(base, url):
            webpage = {
                "@type": "WebPage",
                "name": f"{city} Travel Guide",
                "url": url,
                "inLanguage": "en",
                "about": {"@type": "Place", "name": city},
                "dateModified": city_lastmod(dest),
            }
            return [webpage, {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Destinations", "item": base + "/"},
                {"@type": "ListItem", "position": 2, "name": city, "item": url},
            ]}]
        return page_meta(
            f"{city} Travel Briefing | Time, Weather, Voltage & FX — {SITE_ALT_NAME}",
            f"Plan your trip to {city}, {country}: power is {dest['voltage']} with Type {', '.join(dest['plug_types'])} plugs. Check live time difference, weather, exchange rates, holidays, and advisories.",
            city_path(dest),
            schema_en,
        )

    city = dest["city_name_ko"]
    def schema(base, url):
        webpage = {"@type": "WebPage", "name": f"{city} 여행 준비", "url": url, "inLanguage": "ko",
                   "about": {"@type": "Place", "name": city}}
        webpage["dateModified"] = city_lastmod(dest)
        return [webpage, {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "도시 목록", "item": base + "/"},
            {"@type": "ListItem", "position": 2, "name": city, "item": url},
        ]}]

    return page_meta(f"{city} 여행 준비 | 시차, 날씨, 전압, 입국 정보 — {SITE_NAME}",
                     f"{dest['country_name_ko']} {city} 여행 준비: 현지 전원은 {dest['voltage']}, "
                     f"플러그 {', '.join(dest['plug_types'])}형입니다. 시차와 날씨, 입국 안내, 여행경보의 공식 확인 경로를 살펴보세요.",
                     city_path(dest), schema)


def policy_page(slug: str, lang: str = "ko") -> dict:
    if lang == "en":
        policy = POLICIES_EN[slug]
        meta = page_meta(
            f"{policy['heading']} — {SITE_ALT_NAME}",
            policy["description"],
            f"/{slug}",
            lambda _, url: [{"@type": "WebPage", "name": policy["heading"], "url": url, "inLanguage": "en"}],
        )
        return {**policy, "page_meta": meta}
    policy = POLICIES[slug]
    meta = page_meta(f"{policy['heading']} — {SITE_NAME}", policy["description"], f"/{slug}",
                     lambda _, url: [{"@type": "WebPage", "name": policy["heading"], "url": url, "inLanguage": "ko"}])
    return {**policy, "page_meta": meta}


def link(label: str, href: str) -> str:
    return f'<a href="{escape(href)}">{escape(label)}</a>'


def document_body(body: str, lang: str = "ko") -> str:
    source_policies = POLICIES_EN if lang == "en" else POLICIES
    footer_label = "Site Information" if lang == "en" else "서비스 안내"
    policies = " | ".join(link(p["heading"], f"/{slug}") for slug, p in source_policies.items())
    return f'<main class="document-shell document-copy">{body}<footer aria-label="{footer_label}">{policies}</footer></main>'


def city_index(destinations, lang: str = "ko") -> str:
    key = "city_name_en" if lang == "en" else "city_name_ko"
    return '<ul class="document-index">' + "".join(
        f'<li>{link(dest[key], city_path(dest))}</li>' for dest in destinations
    ) + '</ul>'


def home_body(lang: str = "ko") -> str:
    if lang == "en":
        hubs = " | ".join(
            link(label, path)
            for label, path in (
                ("Flight Fare Ranking", FLIGHTS_PATH),
                (VOLTAGE_TOOL_NAME_EN, VOLTAGE_TOOL_PATH),
                (ENTRY_TOOL_NAME_EN, ENTRY_TOOL_PATH),
                (HOLIDAYS_NAME_EN, HOLIDAYS_TOOL_PATH),
            )
        )
        return document_body(
            f'<h1>{SITE_ALT_NAME}</h1><p>Choose a destination to compare time difference, weather, exchange rates, voltage, holidays, and travel advisories.</p>'
            f'<nav aria-label="Travel Tools"><p>{hubs}</p></nav>'
            f'<nav aria-label="Destinations"><h2>Destinations</h2>{city_index(DESTINATIONS, lang="en")}</nav>',
            lang="en",
        )
    hubs = " | ".join(
        link(label, path)
        for label, path in (
            ("해외 항공권 시세 순위", FLIGHTS_PATH),
            ("국가별 전압과 어댑터 확인", VOLTAGE_TOOL_PATH),
            ("한국 여권 무비자 및 전자입국신고서 비교", ENTRY_TOOL_PATH),
            (HOLIDAYS_NAME, HOLIDAYS_TOOL_PATH),
        )
    )
    return document_body(f'<h1>{SITE_NAME}</h1><p>시차, 날씨, 전압, 입국과 안전 정보를 확인할 여행지를 선택하세요.</p>'
                         f'<nav aria-label="비교 도구"><p>{hubs}</p></nav>'
                         f'<nav aria-label="도시 목록"><h2>도시 목록</h2>{city_index(DESTINATIONS)}</nav>')


def _fare_context(price: dict, lang: str) -> str:
    en = lang == "en"
    direct = price.get("is_direct")
    if direct is None:
        stops = "Stops unknown" if en else "직항 여부 미확인"
    elif en:
        stops = "Direct" if direct else "1+ stop"
    else:
        stops = "직항" if direct else "경유 포함"
    window = escape(price.get("window_label") or ("Round-trip" if en else "왕복"))
    day = escape(price["observed_date"])
    stamp = f'<time datetime="{day}">{day}</time>'
    observed = f"Observed {stamp}" if en else f"관측일 {stamp}"
    if price.get("is_stale"):
        observed += " (older snapshot)" if en else " (이전 캐시)"
    return f"{window} / {stops} / {observed}"


def _fare_baseline(price: dict, lang: str) -> str:
    return escape(price.get("baseline_label") or ("Reference fare" if lang == "en" else "기준 시세"))


def _city_fare_html(dest: dict, origin: dict, flight: dict, lang: str) -> str:
    price = flight.get("price") or {}
    html = ""
    if price.get("state") == "available":
        currency = price["currency"]
        today = _format_fare(round_display_fare(price["today_price"], currency), currency, lang)
        typical = _format_fare(round_display_fare(price["typical_price"], currency), currency, lang)
        label = "Fare" if lang == "en" else "시세"
        html = (f'<p>{_fare_context(price, lang)} / {label} {escape(today)} '
                f'({escape(price["status_label"])}, {_fare_baseline(price, lang)} {escape(typical)})</p>')
    href = flights_direct_link_href(dest["id"], origin.get("code", ""))
    if href:
        text = (f"Compare {dest['city_name_en']} round-trip fare in Flight Ranking" if lang == "en"
                else f"{dest['city_name_ko']} 왕복 항공권 순위에서 비교하기")
        html += f"<p>{link(text, href)}</p>"
    return html


def flights_body(ranking: dict, lang: str = "ko") -> str:
    s = ranking["summary"]
    currency = ranking["origin"]["currency"]
    legacy_annual = any(r["price"].get("baseline_kind") == "annual_p25" for r in ranking["routes"])
    annual_basis = "p75 / p25" if legacy_annual else "p75"
    schedule = escape(ranking["freshness"]["schedule_label"])
    observed = escape(ranking["observed_date"] or ("None yet" if lang == "en" else "아직 없음"))
    origin_label = escape(ranking["origin"]["label"])
    rows = []
    for route in ranking["routes"]:
        price = route["price"]
        city = route["city_en"] if lang == "en" else route["city_ko"]
        if price["state"] == "available":
            diff = price.get("diff_pct")
            baseline = _fare_baseline(price, lang)
            if diff is None:
                comparison = "No baseline" if lang == "en" else "비교 불가"
            else:
                comparison = f"{diff:+}% vs {baseline}" if lang == "en" else f"{baseline} 대비 {diff:+}%"
            fare = _format_fare(route["display_today_price"], currency, lang)
            details = f"{escape(fare)} · {comparison} · {_fare_context(price, lang)}"
        else:
            if lang == "en":
                details = "No cached fare" if price["state"] == "unavailable" else "Fare API not configured"
            else:
                details = "캐시된 시세 없음" if price["state"] == "unavailable" else "시세 API 미설정"
        outbound_links = [
            f'<a href="{escape(route["google_flights_url"])}" rel="noopener noreferrer">{"Google Flights" if lang == "en" else "Google 항공편"}</a>'
        ]
        if price.get("affiliate_url"):
            aff_label = "Check on Aviasales (affiliate)" if lang == "en" else "Aviasales에서 확인 (제휴)"
            outbound_links.append(
                f'<a href="{escape(price["affiliate_url"])}" rel="sponsored noopener noreferrer">{aff_label}</a>'
            )
        rows.append(
            f'<li id="route-{escape(route["dest_id"])}">{link(city, route["city_url"])} ({escape(route["airport_label"])}) — {details}. {" · ".join(outbound_links)}</li>'
        )
    upcoming = s.get("upcoming_baseline_count", 0)
    if lang == "en":
        upcoming_en = f" · Upcoming median: {upcoming} routes" if upcoming else ""
        return document_body(f'''
            <nav aria-label="Breadcrumb">{link("Home", "/")} / Flight Fare Ranking</nav>
            <h1>Flight Fare Ranking</h1>
            <p>Direct-first (including stops) round-trip fares from {origin_label}, ranked by percentage difference from each route’s reference fare.
            Latest observation: {observed}.</p>
            <section><h2>Summary</h2><p>{s["available_count"]} of {s["total_routes"]} routes available
            ({s["cheap_count"]} lower, {s["normal_count"]} near reference, {s["high_count"]} higher).
            {s["direct_count"]} direct · {s["stops_count"]} with stops.</p>
            <p>Recent median: {s["history_baseline_count"]} routes · Annual reference ({annual_basis}): {s["annual_baseline_count"]} routes{upcoming_en}.</p>
            <p>We prioritize the 75th percentile (p75) of round-trip fares departing in 1–30 days, with regional stay lengths.
            Cached fares are not checkout prices. Collection schedule: {schedule}.</p></section>
            <section><h2>Routes</h2><p>{escape(ranking["travel_brands_disclosure"])}</p>
            <ol id="routes">{"".join(rows)}</ol></section>
        ''', lang="en")
    upcoming_ko = f" · 향후 일정 중앙값 {upcoming}개" if upcoming else ""
    return document_body(f'''
        <nav aria-label="현재 위치">{link("홈", "/")} / 항공권 순위</nav>
        <h1>지금 싼 해외 항공권 순위</h1>
        <p>{origin_label} 출발 직항 우선(경유 포함) 왕복 시세를 노선별 기준가 대비 저렴한 순으로 정렬합니다.
        시세가 없는 도시는 마지막에 표시합니다. 최근 관측일: {observed}.</p>
        <section><h2>시세 요약</h2><p>전체 {s['total_routes']}개 노선 중 시세 확인 {s['available_count']}개,
        저렴 {s['cheap_count']}개 · 기준가 수준 {s['normal_count']}개 · 높음 {s['high_count']}개.
        직항 {s['direct_count']}개 · 경유 {s['stops_count']}개 · 시세 미확인 {s['unavailable_count']}개.</p>
        <p>비교 기준: 최근 이력 중앙값 {s['history_baseline_count']}개 · 연간 기준가({annual_basis}) {s['annual_baseline_count']}개{upcoming_ko}.</p>
        <p>관측일에서 1~30일 뒤 출발하는 지역별 체류 조건의 왕복 운임 중 75백분위수(p75)를 대표가로 우선 사용합니다.
        {schedule} 수집한 캐시 시세이며 실시간 결제 운임이 아닙니다.</p></section>
        <section><h2>도시별 항공권 시세</h2><p>{escape(ranking['travel_brands_disclosure'])}</p>
        <ol id="routes">{''.join(rows)}</ol></section>
    ''')


def voltage_tool_body(payload: dict, lang: str = "ko") -> str:
    origin = payload["origin"]
    en = lang == "en"
    name = escape(origin["country_name_en"] if en else origin["country_name_ko"])
    options = "".join(
        f'<option value="{escape(o["code"])}"{" selected" if o["code"] == origin["code"] else ""}>'
        f'{escape(o["country_name_en"] if en else o["country_name_ko"])}</option>'
        for o in payload["origins"]
    )
    pin = (
        {"adapter_needed": "Adapter required", "partial": "Partially compatible", "compatible": "Pins match"}
        if en
        else {"adapter_needed": "핀 어댑터 필요", "partial": "일부 핀만 호환", "compatible": "핀 규격 일치"}
    )
    electric = (
        {"voltage_mismatch": "Voltage mismatch", "check_label": "Check device label", "compatible": "Nominal voltage matches"}
        if en
        else {"voltage_mismatch": "전압대 다름", "check_label": "기기 입력 라벨 확인", "compatible": "정격 전압 일치"}
    )
    rows = "".join(
        f'<tr><th scope="row">{escape(i["country_en"] if en else i["country_ko"])} · {link(i["city_en"] if en else i["city_ko"], i["city_url"])}</th>'
        f'<td>{escape(i["voltage"])}</td><td>{escape(" / ".join(i["plug_types"]))}</td>'
        f'<td>{pin[i["pin_fit"]]}</td><td>{electric[i["electrical_fit"]]}</td></tr>'
        for i in payload["items"]
    )
    faqs = "".join(f'<dt>{escape(q["question"])}</dt><dd>{escape(q["answer"])}</dd>' for q in payload["faqs"])
    adapter = payload["adapter_item"]
    offer = ""
    if adapter:
        if en:
            offer = (
                f'<section><h2>Universal Adapter</h2><p>{escape(payload["adapter_disclosure"])}</p>'
                f'<p><a href="{escape(adapter["url"])}" rel="sponsored noopener noreferrer">{escape(adapter["name"])}</a></p>'
                f'<p>A plug adapter does not convert voltage.</p></section>'
            )
        else:
            offer = (
                f'<section><h2>멀티어댑터 안내</h2><p>{escape(payload["adapter_disclosure"])}</p>'
                f'<p><a href="{escape(adapter["url"])}" rel="sponsored noopener noreferrer">{escape(adapter["name"])}</a></p>'
                f'<p>멀티어댑터는 변압기가 아닙니다.</p></section>'
            )
    s = payload["summary"]
    if en:
        return document_body(f'''
            <nav aria-label="Breadcrumb">{link("Home", "/")} / Voltage &amp; Plugs</nav><h1>{VOLTAGE_TOOL_NAME_EN}</h1>
            <form method="get" action="{VOLTAGE_TOOL_PATH}"><label>Origin <select name="from">{options}</select></label>
            <button type="submit">Check</button></form>
            <p>{name} home power: {origin["voltage"]}V / {origin["frequency"]}Hz · Type {escape(" / ".join(origin["plug_types"]))}.</p>
            <p>Check pin fit and voltage separately. A plug adapter never converts voltage or frequency.</p>
            <table><caption>From {name}: {s["total_countries"]} countries, {s["total_cities"]} cities</caption>
            <thead><tr><th scope="col">Destination</th><th scope="col">Voltage</th><th scope="col">Plugs</th>
            <th scope="col">Pin Fit</th><th scope="col">Voltage</th></tr></thead><tbody>{rows}</tbody></table>
            <section id="faq"><h2>FAQ</h2><dl>{faqs}</dl></section>{offer}
        ''', lang="en")
    return document_body(f'''
        <nav aria-label="현재 위치">{link("홈", "/")} / 전압·플러그</nav><h1>{VOLTAGE_TOOL_NAME}</h1>
        <form method="get" action="{VOLTAGE_TOOL_PATH}"><label>출발국 <select name="from">{options}</select></label>
        <button type="submit">다시 판정</button></form>
        <p>{name} 기준 전원: {origin['voltage']}V / {origin['frequency']}Hz · {escape(' / '.join(origin['plug_types']))}형.</p>
        <p>핀 모양과 전압은 별도로 확인하세요. 핀 규격이 맞아도 기기의 입력 라벨이 현지 전압과 주파수를 지원해야 합니다.</p>
        <table><caption>{name} 출발 · {s['total_countries']}개국 {s['total_cities']}개 도시 전압·플러그 판정표</caption>
        <thead><tr><th scope="col">국가·도시</th><th scope="col">전압·주파수</th><th scope="col">콘센트 형식</th>
        <th scope="col">핀 어댑터 판정</th><th scope="col">전압 판정</th></tr></thead><tbody>{rows}</tbody></table>
        <section id="faq"><h2>자주 묻는 질문</h2><dl>{faqs}</dl></section>{offer}
    ''')


def entry_tool_body(payload: dict, lang: str = "ko") -> str:
    en = lang == "en"
    rows = []
    for i in payload["items"]:
        cities = ", ".join(link(c["city_en"] if en else c["city_ko"], c["city_url"]) for c in i["cities"])
        url = i["primary_link_url"]
        official = (
            f'<a href="{escape(url)}" rel="noopener noreferrer">{escape(i["primary_link_label"])}</a>'
            if url
            else ("Check official portal" if en else "공식 안내 확인 필요")
        )
        date = i["verified_at"]
        if en:
            review = f'<time datetime="{escape(date)}">{escape(date)}</time>' if date else "Reference only"
            rows.append(
                f'<tr><th scope="row">{escape(i["country_en"])}</th><td>{escape(i["category_label"])}</td>'
                f'<td>{official}<br>{review}</td><td>{cities}</td></tr>'
            )
        else:
            review = f'<time datetime="{escape(date)}">{escape(date)}</time>' if date else "미검수 (검수일 미기록)"
            rows.append(f'''<tr><th scope="row">{escape(i['country_ko'])}</th>
                <td>{escape(i['category_label'])}<br>{escape(i['stay_label'])}</td>
                <td>{escape(i['system_name'])}<br>{escape(i['fee_label'])}<br>{escape(i['timing_label'])}</td>
                <td>{escape(i['summary'])}</td><td>{official}<br>{review}</td><td>{cities}</td></tr>''')
    faqs = "".join(f'<dt>{escape(q["question"])}</dt><dd>{escape(q["answer"])}</dd>' for q in payload["faqs"])
    s = payload["summary"]
    if en:
        return document_body(f'''
            <nav aria-label="Breadcrumb">{link("Home", "/")} / Entry Rules</nav><h1>{ENTRY_TOOL_NAME_EN}</h1>
            <p>{escape(payload["scope"]["notice"])}</p>
            <table><caption>{s["total_countries"]} destinations, {s["total_cities"]} cities</caption>
            <thead><tr><th scope="col">Destination</th><th scope="col">Category (KR passport)</th>
            <th scope="col">Official Portal</th><th scope="col">City Briefings</th></tr></thead>
            <tbody>{"".join(rows)}</tbody></table><section id="faq"><h2>FAQ</h2><dl>{faqs}</dl></section>
        ''', lang="en")
    return document_body(f'''
        <nav aria-label="현재 위치">{link('홈', '/')} / 입국 조건 비교</nav><h1>{ENTRY_TOOL_NAME}</h1>
        <p>{escape(payload['scope']['notice'])}</p>
        <table><caption>{s['total_countries']}개 국가·지역, {s['total_cities']}개 도시 입국 조건 (검수일 기록 {s['verified_count']}곳)</caption>
        <thead><tr><th scope="col">국가·지역</th><th scope="col">입국 유형과 체류 조건</th>
        <th scope="col">절차·비용·준비 시기</th><th scope="col">적용 범위와 예외</th>
        <th scope="col">공식 안내와 검수일</th><th scope="col">도시별 가이드</th></tr></thead>
        <tbody>{''.join(rows)}</tbody></table><section id="faq"><h2>자주 묻는 질문</h2><dl>{faqs}</dl></section>
    ''')


def holidays_tool_body(payload: dict, lang: str = "ko") -> str:
    en = lang == "en"
    monthly: dict[str, list[str]] = {}
    long_breaks = []
    for e in payload["events"]:
        if en:
            dates = e["start_date"] if e["duration_days"] == 1 else f'{e["start_date"]} ~ {e["end_date"]} ({e["duration_days"]} days)'
            scope = " / " + escape(e["scope_note"]) if e["scope_note"] else ""
            tentative = " (tentative)" if e["is_tentative"] else ""
            title = escape(e["name_en"] or e["local_name"] or e["name_ko"])
            row = f'<li>{dates}: {escape(e["country_en"])} — {title}{scope}{tentative}</li>'
        else:
            dates = e["start_date"] if e["duration_days"] == 1 else f'{e["start_date"]} ~ {e["end_date"]} ({e["duration_days"]}일)'
            scope = " / " + escape(e["scope_note"]) if e["scope_note"] else ""
            tentative = " (날짜 변동 가능)" if e["is_tentative"] else ""
            row = f'<li>{dates}: {escape(e["country_ko"])} — {escape(e["name_ko"])}{scope}{tentative}</li>'
        monthly.setdefault(e["month"], []).append(row)
        if e["is_long_break"]:
            long_breaks.append(row)
    by_month = "".join(f'<section><h3>{escape(m)}</h3><ul>{"".join(rows)}</ul></section>' for m, rows in monthly.items())
    states = (
        {"has_events": "Listed", "confirmed_empty": "None in range", "unsupported": "Not supported", "unavailable": "Unavailable"}
        if en
        else {"has_events": "일정 수록", "confirmed_empty": "조회 범위 내 해당 일정 없음", "unsupported": "미지원", "unavailable": "수집 자료 없음"}
    )
    countries = []
    for c in payload["countries"]:
        cities = ", ".join(link(city["city_en"] if en else city["city_ko"], city["city_url"]) for city in c["cities"])
        src = c["source"]
        source = (
            f'<p>{link(src["label"], src["url"])} ({"Verified" if en else "검수"} {escape(src["verified_at"])})</p>'
            if src
            else ""
        )
        caveat = f'<p>{escape(c["caveat"])}</p>' if c["caveat"] else ""
        cname = c["country_en"] if en else c["country_ko"]
        countries.append(f'<li>{escape(cname)}: {states[c["holiday_state"]]} — {cities}{caveat}{source}</li>')
    faqs = "".join(f'<dt>{escape(q["question"])}</dt><dd>{escape(q["answer"])}</dd>' for q in payload["faqs"])
    if en:
        return document_body(f'''
            <nav aria-label="Breadcrumb">{link("Home", "/")} / Local Holidays</nav><h1>{HOLIDAYS_NAME_EN}</h1>
            <p>Upcoming public holidays from {escape(payload["reference_date"])} through next year.
            Compare using local destination dates. Unsupported or unavailable does not mean no holidays.</p>
            <section><h2>3+ Day Long Breaks</h2><ul>{"".join(long_breaks) or "<li>None listed</li>"}</ul></section>
            <section><h2>Monthly Public Holidays</h2>{by_month or "<p>None listed</p>"}</section>
            <section><h2>Coverage &amp; Sources</h2><p>Base feed: {link("Nager.Date", "https://date.nager.at/")}.</p><ul>{"".join(countries)}</ul></section>
            <section id="faq"><h2>FAQ</h2><dl>{faqs}</dl></section>
        ''', lang="en")
    return document_body(f'''
        <nav aria-label="현재 위치">{link('홈', '/')} / 연휴 캘린더</nav><h1>{HOLIDAYS_NAME}</h1>
        <p>{escape(payload['reference_date'])} (한국 시간)부터 다음 해 말까지의 수록 일정입니다.
        현지 날짜로 여행 기간과 비교하세요. 미지원 또는 미수집은 휴일이 없다는 뜻이 아닙니다.</p>
        <section><h2>3일 이상 이어지는 연휴</h2><ul>{''.join(long_breaks) or '<li>수록된 연휴 없음</li>'}</ul></section>
        <section><h2>월별 현지 공휴일</h2>{by_month or '<p>수록된 일정 없음</p>'}</section>
        <section><h2>국가별 적용 도시와 출처</h2><p>기본 자료: {link('Nager.Date', 'https://date.nager.at/')}.
        공식 보강 자료가 있는 날짜에는 해당 자료를 우선합니다.</p><ul>{''.join(countries)}</ul></section>
        <section id="faq"><h2>자주 묻는 질문</h2><dl>{faqs}</dl></section>
    ''')


def city_body(
    dest: dict,
    advisory: dict,
    origin: dict,
    holidays: list[dict] | None = None,
    flight: dict | None = None,
    lang: str = "ko",
) -> str:
    if lang == "en":
        d = localize_destination(dest, "en")
        orig = localize_origin(origin, "en")
        adv = localize_advisory(advisory, "en")
        city = escape(d["city_name_en"])
        power = power_view(orig, d)
        pin = {"compatible": "Plug pins match", "partial": "Check socket type per venue", "adapter_needed": "Pin adapter required"}[power["pin_fit"]]
        voltage = {
            "compatible": "Nominal voltage matches.",
            "voltage_mismatch": "Voltage differs from your origin. Do not plug in single-voltage appliances directly.",
            "check_label": "Check your device input voltage label.",
        }[power["electrical_fit"]]
        us_advisory_text = escape(adv.get("us_title") or adv.get("us_label") or "Check official travel advisories")
        us_advisory_url = adv.get("us_link") or US_ADVISORIES_URL
        guide = get_city_guide(d["id"], "en")
        guide_html = ""
        if guide:
            transfers = "".join(
                f'<li><strong>{escape(t["airport"])}</strong>: {escape(t["mode"])}, {escape(t["duration"])}, {escape(t["fare"])}. {escape(t["note"])}</li>'
                for t in guide["airport_transfers"]
            )
            prices = "".join(
                f'<li><strong>{escape(p["item"])}</strong>: {escape(p["range"])} ({escape(p["basis"])})</li>'
                for p in guide["price_anchors"]
            )
            pitfalls = "".join(
                f'<li><strong>{escape(tip["when"])}</strong>: {escape(tip["tip"])}</li>'
                for tip in guide["local_pitfalls"]
            )
            faqs = "".join(f'<dt>{escape(qa["q"])}</dt><dd>{escape(qa["a"])}</dd>' for qa in guide["faqs"])
            guide_html = (
                f'<section><h2>Airport Transfers and Local Prices ({escape(guide["as_of"])} reference)</h2>'
                f'<ul>{transfers}</ul><ul>{prices}</ul><ul>{pitfalls}</ul></section>'
                f'<section><h2>{city} Travel FAQ</h2><dl>{faqs}</dl></section>'
            )
        holidays_html = ""
        if holidays:
            holiday_items = []
            for day in holidays:
                date_str = day["date"] if not day.get("end_date") else f'{day["date"]}~{day["end_date"]}'
                label = day.get("name") or day.get("localName") or ""
                local_name = day.get("localName")
                suffix = f" ({local_name})" if local_name and local_name != label else ""
                holiday_items.append(
                    f'<li><time datetime="{escape(day["date"])}">{escape(date_str)}</time> {escape(label)}{escape(suffix)}</li>'
                )
            holidays_html = f'<section><h2>Upcoming Local Holidays</h2><ul>{"".join(holiday_items)}</ul></section>'
        flight_html = ""
        if flight:
            f_orig = flight["origin"]
            f_dest = flight["destination"]
            f_note = f'<p>{escape(f_dest["note"])}</p>' if f_dest.get("note") else ""
            f_price_html = _city_fare_html(dest, origin, flight, lang)
            flight_html = (
                f'<section><h2>Flight Prices</h2>'
                f'<p>{escape(f_orig["code"])} ({escape(f_orig["label"])}) → {escape(f_dest["code"])} ({escape(f_dest["label"])})</p>'
                f'{f_price_html}{f_note}'
                f'<p>{link("Track dates on Google Flights", flight["google_flights_url"])}</p></section>'
            )
        return document_body(f'''
            <nav aria-label="Breadcrumb">{link("Destinations", "/")} / <span aria-current="page">{city}</span></nav>
            <h1>{city} Travel Briefing</h1>
            <p>{escape(d["country_name_en"])}, {escape(d["timezone"])}, {escape(d["currency_code"])}</p>
            <section><h2>Entry Requirements</h2>
            <p>Check entry rules for your passport nationality directly with the destination government portal below.</p>
            <ul><li>{link(d["entry_link_label"], d["entry_link_url"])}</li></ul></section>
            <section><h2>Voltage and Plugs</h2><p>Local power: {escape(d["voltage"])}, Type {escape(" / ".join(d["plug_types"]))}.</p>
            <p>From {escape(orig["name_en"])}: {pin}. {voltage} A pin adapter does not convert voltage.</p></section>
            <section><h2>Travel Advisory and Safety</h2><p>{us_advisory_text}</p>
            <p>{link("U.S. Department of State Travel Advisories", us_advisory_url)}</p>
            <p>Practical local tips (separate from official government advisories)</p>
            <ul>{''.join(f'<li>{escape(note)}</li>' for note in d["safety_notes"])}</ul></section>
            {holidays_html}
            {guide_html}
            {flight_html}
            <nav aria-label="Popular Destinations"><h2>Popular Destinations</h2>
            {city_index((x for x in DESTINATIONS if x["popular"] and x["id"] != d["id"]), lang="en")}</nav>
        ''', lang="en")

    city = escape(dest["city_name_ko"])
    entry = dest["entry_requirements"]
    entry_date = entry["verified_at"]
    entry_status = (f'한국 일반여권 단기 관광 기준 (검수 <time datetime="{escape(entry_date)}">{escape(entry_date)}</time>)'
                    if entry_date else "미검수 참고 정보 (검수일 미기록)")
    entry_links = [(dest["entry_link_label"], dest["entry_link_url"])]
    entry_links += [(urlsplit(url).hostname or "근거 문서", url) for url in entry["official_sources"] if url != dest["entry_link_url"]]
    power = power_view(origin, dest)
    pin = {"compatible": "핀 규격 일치", "partial": "콘센트별 핀 확인", "adapter_needed": "핀 어댑터 필요"}[power["pin_fit"]]
    voltage = {"compatible": "정격 전압이 같습니다.",
               "voltage_mismatch": "출발지와 전압대가 다릅니다. 단일 전압 기기를 바로 연결하지 마세요.",
               "check_label": "기기의 입력 전압 범위를 확인하세요."}[power["electrical_fit"]]
    safety = dest["safety_review"]
    safety_url = safety["official_sources"][0] if safety else MOFA_URL
    safety_note = (f'<p>원문 검수 <time datetime="{escape(safety["verified_at"])}">{escape(safety["verified_at"])}</time>: '
                   f'{escape(safety["summary"])}</p>') if safety else ""
    # Never publish a single level for regional, special, or incomplete feed responses.
    current = escape(advisory["mofa_label"])
    if advisory["mofa_summary"]:
        current += f' — {escape(advisory["mofa_summary"])}'
    guide = get_city_guide(dest["id"], "ko")
    guide_html = ""
    if guide:
        transfers = "".join(
            f'<li><strong>{escape(t["airport"])}</strong>: {escape(t["mode"])}, {escape(t["duration"])}, {escape(t["fare"])}. {escape(t["note"])}</li>'
            for t in guide["airport_transfers"]
        )
        prices = "".join(
            f'<li><strong>{escape(p["item"])}</strong>: {escape(p["range"])} ({escape(p["basis"])})</li>'
            for p in guide["price_anchors"]
        )
        pitfalls = "".join(
            f'<li><strong>{escape(tip["when"])}</strong>: {escape(tip["tip"])}</li>'
            for tip in guide["local_pitfalls"]
        )
        faqs = "".join(
            f'<dt>{escape(qa["q"])}</dt><dd>{escape(qa["a"])}</dd>'
            for qa in guide["faqs"]
        )
        guide_html = (
            f'<section><h2>공항 이동과 체감 물가 ({escape(guide["as_of"])} 참고)</h2>'
            f'<ul>{transfers}</ul><ul>{prices}</ul><ul>{pitfalls}</ul></section>'
            f'<section><h2>{city} 여행 자주 묻는 질문</h2><dl>{faqs}</dl></section>'
        )
    holidays_html = ""
    if holidays:
        holiday_items = []
        for day in holidays:
            date_str = day["date"] if not day.get("end_date") else f'{day["date"]}~{day["end_date"]}'
            label = day.get("name_ko") or day.get("name") or day.get("localName") or ""
            orig = day.get("localName")
            suffix = f" ({orig})" if orig and orig != label else ""
            holiday_items.append(f'<li><time datetime="{escape(day["date"])}">{escape(date_str)}</time> {escape(label)}{escape(suffix)}</li>')
        holidays_html = f'<section><h2>다가오는 현지 공휴일</h2><ul>{"".join(holiday_items)}</ul></section>'
    flight_html = ""
    if flight:
        f_orig = flight["origin"]
        f_dest = flight["destination"]
        f_hours = dest.get("flight_hours_from_kr") if origin.get("code") == "KR" else None
        f_time = f'<p>한국 출발 기준 예상 비행 시간: {escape(f_hours)}</p>' if f_hours else ""
        f_note = f'<p>{escape(f_dest["note"])}</p>' if f_dest.get("note") else ""
        f_price_html = _city_fare_html(dest, origin, flight, lang)
        flight_html = (
            f'<section><h2>항공권 가격</h2>'
            f'<p>{escape(f_orig["code"])} ({escape(f_orig["label"])}) → {escape(f_dest["code"])} ({escape(f_dest["label"])})</p>'
            f'{f_price_html}{f_time}{f_note}'
            f'<p>{link("Google 항공편에서 날짜별 추적하기", flight["google_flights_url"])}</p></section>'
        )
    return document_body(f'''
        <nav aria-label="현재 위치">{link("도시 목록", "/")} / <span aria-current="page">{city}</span></nav>
        <h1>{city} 여행 준비</h1>
        <p>{escape(dest["country_name_ko"])}, {escape(dest["timezone"])}, {escape(dest["currency_code"])}</p>
        <section><h2>입국 준비</h2><p>{entry_status}</p><p>{escape(dest["visa_summary"])}</p>
        <ul>{''.join(f'<li>{link(label, url)}</li>' for label, url in entry_links)}</ul></section>
        <section><h2>전압과 플러그</h2><p>현지 {escape(dest["voltage"])}, {escape(" / ".join(dest["plug_types"]))} 타입.</p>
        <p>{escape(origin["name_ko"])} 출발 기준: {pin}. {voltage} 핀 어댑터는 변압기가 아닙니다. 기기의 입력 전압과 주파수를 확인하세요.</p></section>
        <section><h2>여행경보와 안전</h2><p>{current}</p>{safety_note}
        <p>{link("외교부 지역별 경보 지도", safety_url)}</p>
        <p>생활 및 여행 참고사항 (공식 경보와 별도)</p>
        <ul>{''.join(f'<li>{escape(note)}</li>' for note in dest["safety_notes"])}</ul></section>
        {holidays_html}
        {guide_html}
        {flight_html}
        <nav aria-label="주요 여행지"><h2>주요 여행지</h2>
        {city_index(d for d in DESTINATIONS if d["popular"] and d["id"] != dest["id"])}</nav>
    ''')


def policy_body(page: dict, lang: str = "ko") -> str:
    sections = []
    for item in page["sections"]:
        links = "".join(f'<li>{link(label, url)}</li>' for label, url in item["links"])
        sections.append(f'<section><h2>{escape(item["heading"])}</h2><p>{escape(item["text"])}</p>'
                        + (f'<ul>{links}</ul>' if links else '') + '</section>')
    back_label = "Back to city briefings" if lang == "en" else "도시 브리핑으로 돌아가기"
    return document_body(f'{link(back_label, "/")}<h1>{escape(page["heading"])}</h1>{"".join(sections)}', lang=lang)


HEAD_START = "<!-- trip:head:start -->"
HEAD_END = "<!-- trip:head:end -->"
ROOT = '<div id="root"></div>'
BARE_TEMPLATE = f'<!doctype html><html lang="ko"><head><meta charset="utf-8">' \
                f'<meta name="viewport" content="width=device-width, initial-scale=1">{HEAD_START}{HEAD_END}' \
                f'</head><body>{ROOT}</body></html>'


# Travelpayouts Drive (affiliate link conversion and travel offers), installed site-wide by the owner's
# decision on 2026-12-01. Disclosed in /privacy and /terms and in the footer. Snippet as issued by Travelpayouts.
TRAVELPAYOUTS_DRIVE_SNIPPET = """<script nowprocket data-noptimize="1" data-cfasync="false" data-wpfc-render="false" seraph-accel-crit="1" data-no-defer="1" data-cmp-ab="2">
  (function () {
      var script = document.createElement("script");
      script.async = 1;
      script.setAttribute("data-cmp-ab","2");
      script.src = 'https://emrldco.com/NjA5NzY1.js?t=609765';
      document.head.appendChild(script);
  })();
</script>"""


def render_html(static_dir: Path, meta: dict, body: str, *, lang: str = "ko") -> str:
    try:
        template = (static_dir / "index.html").read_text(encoding="utf-8")
    except FileNotFoundError:
        template = BARE_TEMPLATE  # Documents work without JS or a frontend build.
    if lang == "en":
        template = template.replace('<html lang="ko">', '<html lang="en">', 1)
    before, start, marked = template.partition(HEAD_START)
    _, end, after = marked.partition(HEAD_END)
    if not (start and end) or ROOT not in after:
        raise RuntimeError("Frontend index template does not match the public document build; rebuild frontend")
    title, description, canonical, og_type = (escape(meta[k]) for k in ("title", "description", "canonical", "og_type"))
    schema = json.dumps(meta["schema"], ensure_ascii=False).replace("<", "\\u003c")
    site_name = SITE_ALT_NAME if lang == "en" else SITE_NAME
    og_locale = "en_US" if lang == "en" else "ko_KR"
    head = f'''
    <title>{title}</title>
    <meta name="description" content="{description}">
    <link rel="canonical" href="{canonical}">
    <meta property="og:site_name" content="{escape(site_name)}">
    <meta property="og:locale" content="{og_locale}">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{description}">
    <meta property="og:url" content="{canonical}">
    <meta property="og:type" content="{og_type}">
    <meta name="twitter:card" content="summary">
    <meta name="naver-site-verification" content="9a71d3642bcff349e60419174b1d8513d34d72c7">
    <script id="trip-schema" type="application/ld+json">{schema}</script>
    {TRAVELPAYOUTS_DRIVE_SNIPPET}
    '''
    return before + head + after.replace(ROOT, f'<div id="root">{body}</div>', 1)


def sitemap_xml() -> bytes:
    base = public_base_url()
    tree = Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    urls = [
        ("/", None),
        (FLIGHTS_PATH, None),
        (VOLTAGE_TOOL_PATH, None),
        (ENTRY_TOOL_PATH, None),
        (HOLIDAYS_TOOL_PATH, None),
        *((city_path(d), city_lastmod(d)) for d in DESTINATIONS),
        *((f"/{slug}", None) for slug in POLICIES),
    ]
    for path, updated in urls:
        element = SubElement(tree, "url")
        SubElement(element, "loc").text = base + path
        if updated:
            SubElement(element, "lastmod").text = updated
    return tostring(tree, encoding="utf-8", xml_declaration=True)


def llms_text() -> str:
    base = public_base_url()
    policies = [f"- [{p['heading']}]({base}/{slug}): {p['description']}" for slug, p in POLICIES.items()]
    cities = [f"- [{d['city_name_ko']} — {d['country_name_ko']}]({base}{city_path(d)})" for d in DESTINATIONS]
    sources = ", ".join(label.split(" — ")[0] for label, _ in SOURCES)
    return "\n".join([
        f"# {SITE_NAME}", "", "> 출발지와 여행지의 시차, 날씨, 전압, 입국, 안전 정보를 비교하는 한국어 여행 준비 서비스.",
        "", f"{sources}에서 수집합니다. 기본 매일 오전 6시 30분(한국 시간)에 갱신을 시도합니다. "
        "입국 및 안전 정보의 원문 검수일은 자동 수집 시각과 별도이며, 미검수나 조회 실패를 표시합니다.",
        "", "## 서비스 및 정책", "", f"- [도시 목록]({base}/)",
        f"- [해외 항공권 시세 순위]({base}{FLIGHTS_PATH}): 출발지별 직항 우선(경유 포함) 왕복 시세와 노선별 중앙값·연간 기준가 대비 가격 비교.",
        f"- [{VOLTAGE_TOOL_NAME}]({base}{VOLTAGE_TOOL_PATH}): 출발국별 핀 호환 여부와 현지 전압·주파수 비교.",
        f"- [{ENTRY_TOOL_NAME}]({base}{ENTRY_TOOL_PATH}): 단기 관광 입국 조건, 비용, 준비 시기와 공식 안내.",
        f"- [{HOLIDAYS_NAME}]({base}{HOLIDAYS_TOOL_PATH}): 월별 연휴, 도시별 적용 범위와 미보강 안내.",
        *policies, "", "## 도시별 브리핑", "", *cities, "",
    ])

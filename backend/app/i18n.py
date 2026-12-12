"""Language negotiation and English localization tables for TripWiki (issue #48)."""

from __future__ import annotations

import re
from typing import Any, Literal

Lang = Literal["ko", "en"]

ISSUES_URL = "https://github.com/wingcraft-co/tripwiki/issues"
MOFA_URL = "https://www.0404.go.kr/ntnSafetyInfo/list"
US_ADVISORIES_URL = "https://travel.state.gov/content/travel/en/traveladvisories/traveladvisories.html"

_LANG_TAG_RE = re.compile(r"^\s*([A-Za-z*][A-Za-z0-9_-]*)(?:\s*;\s*q\s*=\s*([0-9.]+))?")


def resolve_lang(lang_param: str | None = None, accept_language: str | None = None) -> Lang:
    """Resolve display language: explicit ?lang wins, else Accept-Language (ko* -> ko, other -> en).

    Bare requests without ?lang or Accept-Language default to 'ko' for legacy tests and Korean crawlers.
    """
    if lang_param:
        norm = lang_param.strip().lower()
        if norm.startswith("en"):
            return "en"
        if norm.startswith("ko"):
            return "ko"

    if accept_language and accept_language.strip():
        parsed: list[tuple[float, int, str]] = []
        for idx, raw in enumerate(accept_language.split(",")):
            m = _LANG_TAG_RE.match(raw)
            if not m:
                continue
            tag = m.group(1).lower()
            if tag == "*":
                continue
            q = 1.0
            if m.group(2) is not None:
                try:
                    q = float(m.group(2))
                except ValueError:
                    q = 0.0
            if q > 0:
                parsed.append((q, -idx, tag))
        if parsed:
            parsed.sort(reverse=True)
            primary = parsed[0][2]
            return "ko" if primary.startswith("ko") else "en"

    return "ko"


ORIGIN_CITY_EN: dict[str, str] = {
    "KR": "Seoul",
    "US": "New York",
    "US-W": "Los Angeles",
    "JP": "Tokyo",
    "GB": "London",
    "DE": "Frankfurt",
    "AU": "Sydney",
    "CA": "Vancouver",
    "SG": "Singapore",
    "TW": "Taipei",
}

REGION_EN: dict[str, str] = {
    "동아시아": "East Asia",
    "동남아시아": "Southeast Asia",
    "유럽": "Europe",
    "미주": "Americas",
    "대양주": "Oceania",
    "중동": "Middle East",
}

CURRENCY_NAME_EN: dict[str, str] = {
    "AED": "UAE Dirham",
    "AUD": "Australian Dollar",
    "CAD": "Canadian Dollar",
    "CHF": "Swiss Franc",
    "CNY": "Chinese Yuan",
    "CZK": "Czech Koruna",
    "EUR": "Euro",
    "GBP": "British Pound",
    "HKD": "Hong Kong Dollar",
    "IDR": "Indonesian Rupiah",
    "JPY": "Japanese Yen",
    "KRW": "South Korean Won",
    "MYR": "Malaysian Ringgit",
    "NZD": "New Zealand Dollar",
    "PHP": "Philippine Peso",
    "SGD": "Singapore Dollar",
    "THB": "Thai Baht",
    "TRY": "Turkish Lira",
    "TWD": "New Taiwan Dollar",
    "USD": "US Dollar",
    "VND": "Vietnamese Dong",
}

DEST_AIRPORTS_EN: dict[str, dict[str, str]] = {
    "jp-tokyo": {"code": "TYO", "label": "Tokyo (Narita, Haneda)"},
    "jp-osaka": {"code": "OSA", "label": "Osaka (Kansai, Itami)"},
    "jp-fukuoka": {"code": "FUK", "label": "Fukuoka"},
    "jp-sapporo": {"code": "SPK", "label": "Sapporo (New Chitose)"},
    "jp-okinawa": {"code": "OKA", "label": "Okinawa (Naha)"},
    "tw-taipei": {"code": "TPE", "label": "Taipei (Taoyuan, Songshan)"},
    "hk-hongkong": {"code": "HKG", "label": "Hong Kong"},
    "cn-shanghai": {"code": "SHA", "label": "Shanghai (Pudong, Hongqiao)"},
    "cn-beijing": {"code": "BJS", "label": "Beijing (Capital, Daxing)"},
    "vn-danang": {"code": "DAD", "label": "Da Nang"},
    "vn-nhatrang": {"code": "CXR", "label": "Nha Trang (Cam Ranh)"},
    "vn-phuquoc": {"code": "PQC", "label": "Phu Quoc"},
    "vn-hanoi": {"code": "HAN", "label": "Hanoi (Noi Bai)"},
    "vn-hochiminh": {"code": "SGN", "label": "Ho Chi Minh City (Tan Son Nhat)"},
    "th-bangkok": {"code": "BKK", "label": "Bangkok (Suvarnabhumi, Don Mueang)"},
    "th-chiangmai": {"code": "CNX", "label": "Chiang Mai"},
    "th-phuket": {"code": "HKT", "label": "Phuket"},
    "sg-singapore": {"code": "SIN", "label": "Singapore (Changi)"},
    "ph-cebu": {"code": "CEB", "label": "Cebu (Mactan)"},
    "id-bali": {"code": "DPS", "label": "Bali (Ngurah Rai)"},
    "my-kotakinabalu": {"code": "BKI", "label": "Kota Kinabalu"},
    "my-kualalumpur": {"code": "KUL", "label": "Kuala Lumpur"},
    "fr-paris": {"code": "PAR", "label": "Paris (CDG, Orly)"},
    "gb-london": {"code": "LON", "label": "London (Heathrow, Gatwick)"},
    "it-rome": {"code": "ROM", "label": "Rome (Fiumicino)"},
    "es-barcelona": {"code": "BCN", "label": "Barcelona (El Prat)"},
    "ch-interlaken": {
        "code": "ZRH",
        "label": "Zurich",
        "note": "Interlaken has no airport; routes use Zurich Airport (about 2 hr 10 min by direct SBB train).",
    },
    "cz-prague": {"code": "PRG", "label": "Prague"},
    "de-frankfurt": {"code": "FRA", "label": "Frankfurt"},
    "tr-istanbul": {"code": "IST", "label": "Istanbul"},
    "us-newyork": {"code": "NYC", "label": "New York (JFK, Newark, LaGuardia)"},
    "us-la": {"code": "LAX", "label": "Los Angeles"},
    "us-hawaii": {"code": "HNL", "label": "Honolulu"},
    "gu-guam": {"code": "GUM", "label": "Guam"},
    "ca-vancouver": {"code": "YVR", "label": "Vancouver"},
    "au-sydney": {"code": "SYD", "label": "Sydney"},
    "au-melbourne": {"code": "MEL", "label": "Melbourne (Tullamarine)"},
    "nz-auckland": {"code": "AKL", "label": "Auckland"},
    "ae-dubai": {"code": "DXB", "label": "Dubai"},
    "kr-seoul": {"code": "SEL", "label": "Seoul (Incheon, Gimpo)"},
}

ORIGIN_AIRPORTS_EN: dict[str, dict[str, str]] = {
    "KR": {"code": "SEL", "label": "Seoul (Incheon, Gimpo)"},
    "US": {"code": "NYC", "label": "New York (JFK, Newark)"},
    "US-W": {"code": "LAX", "label": "Los Angeles"},
    "JP": {"code": "TYO", "label": "Tokyo (Narita, Haneda)"},
    "GB": {"code": "LON", "label": "London (Heathrow, Gatwick)"},
    "DE": {"code": "FRA", "label": "Frankfurt"},
    "AU": {"code": "SYD", "label": "Sydney"},
    "CA": {"code": "YVR", "label": "Vancouver"},
    "SG": {"code": "SIN", "label": "Singapore (Changi)"},
    "TW": {"code": "TPE", "label": "Taipei (Taoyuan, Songshan)"},
}

US_ADVISORY_LEVELS_EN: dict[int, str] = {
    1: "Level 1: Exercise Normal Precautions",
    2: "Level 2: Exercise Increased Caution",
    3: "Level 3: Reconsider Travel",
    4: "Level 4: Do Not Travel",
}

MOFA_LEVELS_EN: dict[int, str] = {
    1: "Level 1 (Exercise Caution)",
    2: "Level 2 (Reconsider Travel)",
    3: "Level 3 (Departure Recommended)",
    4: "Level 4 (Travel Ban)",
}

HOLIDAY_SOURCES_EN: dict[str, str] = {
    "TH": "Bank of Thailand Financial Institutions' Holidays (No. 31/2568, No. 37/2569)",
    "TW": "Taiwan Directorate-General of Personnel Administration Official Calendar",
    "CN": "General Office of the State Council 2027 Holiday Schedule Notice",
    "ID": "Indonesia Joint Ministerial Decree (SKB 3 Menteri) 2027 National Holidays",
    "VN": "Vietnam Ministry of Home Affairs Notice 11483/TB-BNV",
    "PH": "Philippines Presidential Proclamation No. 1427 (Islamic holidays added upon proclamation)",
    "AE": "UAE Official Government Public Holidays (Islamic dates confirmed by moon sighting)",
    "GU": "Guam Code Annotated 1 GCA §1000",
}

DEST_ESSENTIALS_EN: dict[str, dict[str, Any]] = {
    "jp-tokyo": {
        "language": "Japanese",
        "tap_water": "Safe to drink (bottled water if sensitive)",
        "tip_culture": "No tipping (some izakayas charge an otoshi seating fee)",
        "payment_tip": "Cards and IC cards (Suica/PASMO) widely accepted; carry small cash for small eateries",
        "entry_link_label": "Visit Japan Web",
        "entry_link_url": "https://vjw-lp.digital.go.jp/en/",
        "safety_notes": [
            "Review earthquake evacuation signs in hotels and transit stations",
            "Avoid street touts in Shinjuku and Shibuya late at night",
            "Keep phone calls off on trains; stand on the left on Tokyo escalators",
        ],
    },
    "jp-osaka": {
        "language": "Japanese",
        "tap_water": "Safe to drink",
        "tip_culture": "No tipping",
        "payment_tip": "Cards and ICOCA widely used; carry cash for Dotonbori stalls and small ramen shops",
        "entry_link_label": "Visit Japan Web",
        "entry_link_url": "https://vjw-lp.digital.go.jp/en/",
        "safety_notes": [
            "Keep track of belongings in crowded Dotonbori and Shinsaibashi areas",
            "Stand on the right on Osaka escalators (opposite of Tokyo)",
            "Summers are hot and humid; stay hydrated",
        ],
    },
    "jp-fukuoka": {
        "language": "Japanese",
        "tap_water": "Safe to drink",
        "tip_culture": "No tipping",
        "payment_tip": "Cards work in most downtown venues; cash is required at yatai stalls and small towns",
        "entry_link_label": "Visit Japan Web",
        "entry_link_url": "https://vjw-lp.digital.go.jp/en/",
        "safety_notes": [
            "Check terminal transfers between Fukuoka International and Domestic terminals",
            "Carry cash for Nakasu yatai food stalls",
        ],
    },
    "jp-sapporo": {
        "language": "Japanese",
        "tap_water": "Safe to drink",
        "tip_culture": "No tipping",
        "payment_tip": "Cards widely accepted downtown; carry cash for small shops in Biei and Otaru",
        "entry_link_label": "Visit Japan Web",
        "entry_link_url": "https://vjw-lp.digital.go.jp/en/",
        "safety_notes": [
            "Winter sidewalks get icy; wear non-slip boots or attachable ice cleats",
            "Sub-zero weather drains smartphone batteries quickly",
        ],
    },
    "jp-okinawa": {
        "language": "Japanese",
        "tap_water": "Safe to drink (hard water; many prefer bottled)",
        "tip_culture": "No tipping",
        "payment_tip": "Cards accepted at resorts and malls; keep cash for parking lots and local diners",
        "entry_link_label": "Visit Japan Web",
        "entry_link_url": "https://vjw-lp.digital.go.jp/en/",
        "safety_notes": [
            "Drive on the left; a 1949 Geneva IDP is required for car rentals",
            "Check typhoon advisories during summer and early autumn",
        ],
    },
    "tw-taipei": {
        "language": "Mandarin Chinese (Traditional)",
        "tap_water": "Boil or drink bottled water",
        "tip_culture": "No tipping (some hotels/restaurants add 10% service charge)",
        "payment_tip": "EasyCard for MRT and convenience stores; cash needed for night markets and local diners",
        "entry_link_label": "Taiwan Arrival Card (TWAC)",
        "entry_link_url": "https://twac.immigration.gov.tw",
        "safety_notes": [
            "No eating or drinking inside Taipei MRT paid zones (strictly fined)",
            "Pack a folding umbrella for frequent passing showers",
        ],
    },
    "hk-hongkong": {
        "language": "Cantonese, English",
        "tap_water": "Boil or drink bottled water",
        "tip_culture": "10% service charge usually included at sit-down restaurants",
        "payment_tip": "Octopus (physical or Apple Pay) and contactless cards work widely; keep cash for local cafes and taxis",
        "entry_link_label": "Hong Kong Tourism Board",
        "entry_link_url": "https://www.discoverhongkong.com/eng/",
        "safety_notes": [
            "Check Hong Kong Observatory typhoon signals during summer and autumn",
            "Indoor air conditioning is very strong; carry a light layer",
        ],
    },
    "cn-shanghai": {
        "language": "Mandarin Chinese (Simplified)",
        "tap_water": "Drink bottled water only",
        "tip_culture": "No tipping",
        "payment_tip": "Alipay and WeChat Pay (linked to international cards) are essential; cash and foreign physical cards are often declined",
        "entry_link_label": "China NIA Arrival Card",
        "entry_link_url": "https://s.nia.gov.cn/ArrivalCardFillingPC/",
        "safety_notes": [
            "Set up Alipay/WeChat Pay and a travel eSIM or roaming before landing",
            "Carry your passport for attraction bookings and high-speed rail",
        ],
    },
    "cn-beijing": {
        "language": "Mandarin Chinese (Simplified)",
        "tap_water": "Drink bottled water only",
        "tip_culture": "No tipping",
        "payment_tip": "Alipay and WeChat Pay (linked to foreign cards) are essential for dining and tickets",
        "entry_link_label": "China NIA Arrival Card",
        "entry_link_url": "https://s.nia.gov.cn/ArrivalCardFillingPC/",
        "safety_notes": [
            "Book Forbidden City and major museums online days ahead with passport details",
            "Carry your physical passport daily for security checkpoints",
        ],
    },
    "vn-danang": {
        "language": "Vietnamese",
        "tap_water": "Drink bottled water only",
        "tip_culture": "Small tips customary for spas and bellhops (VND 20,000~50,000)",
        "payment_tip": "Link card in Grab for rides; carry VND cash for markets and local eateries",
        "entry_link_label": "Vietnam Pre-Arrival (PAI)",
        "entry_link_url": "https://prearrival.immigration.gov.vn/",
        "safety_notes": [
            "E-cigarettes and vapes are banned in Vietnam",
            "Watch motorbike traffic carefully when crossing streets",
        ],
    },
    "vn-nhatrang": {
        "language": "Vietnamese",
        "tap_water": "Drink bottled water only",
        "tip_culture": "Small tips customary for spas and resort porters",
        "payment_tip": "VND cash for local venues plus ATM withdrawals or cards at resorts",
        "entry_link_label": "Vietnam Pre-Arrival (PAI)",
        "entry_link_url": "https://prearrival.immigration.gov.vn/",
        "safety_notes": [
            "E-cigarettes and vapes are banned in Vietnam",
            "Confirm per-100g vs per-kg pricing at local seafood restaurants",
        ],
    },
    "vn-phuquoc": {
        "language": "Vietnamese",
        "tap_water": "Drink bottled water only",
        "tip_culture": "Small tips customary for spas and resort staff",
        "payment_tip": "Resorts accept cards; keep VND cash for night markets and local eateries",
        "entry_link_label": "Vietnam Pre-Arrival (PAI)",
        "entry_link_url": "https://prearrival.immigration.gov.vn/",
        "safety_notes": [
            "E-cigarettes and vapes are banned in Vietnam",
            "Use reef-safe sunscreen and mosquito repellent for outdoor tours",
        ],
    },
    "vn-hanoi": {
        "language": "Vietnamese",
        "tap_water": "Drink bottled water only",
        "tip_culture": "Small tips customary for spas and hotel porters",
        "payment_tip": "Grab with card for rides; Old Quarter cafes and street food are mostly VND cash",
        "entry_link_label": "Vietnam Pre-Arrival (PAI)",
        "entry_link_url": "https://prearrival.immigration.gov.vn/",
        "safety_notes": [
            "E-cigarettes and vapes are banned in Vietnam",
            "Walk steadily across traffic so motorbikes can steer around you",
        ],
    },
    "vn-hochiminh": {
        "language": "Vietnamese",
        "tap_water": "Drink bottled water only",
        "tip_culture": "Small tips customary for spas and tour guides",
        "payment_tip": "Malls and modern cafes accept cards; local eateries and markets require VND cash",
        "entry_link_label": "Vietnam Pre-Arrival (PAI)",
        "entry_link_url": "https://prearrival.immigration.gov.vn/",
        "safety_notes": [
            "E-cigarettes and vapes are banned in Vietnam",
            "Avoid holding your phone loosely near curbs due to motorbike snatching",
        ],
    },
    "th-bangkok": {
        "language": "Thai",
        "tap_water": "Drink bottled water only",
        "tip_culture": "Small tips customary for massage (THB 50~100) and porters (THB 20~50)",
        "payment_tip": "Malls and hotels take cards; carry THB cash for night markets, street food, and BTS",
        "entry_link_label": "Thailand Digital Arrival Card (TDAC)",
        "entry_link_url": "https://tdac.immigration.go.th/",
        "safety_notes": [
            "Use Grab/Bolt or metered taxis; avoid unofficial tuk-tuk gem/tailor detours",
            "Cover shoulders and knees when entering royal temples",
        ],
    },
    "th-chiangmai": {
        "language": "Thai",
        "tap_water": "Drink bottled water only",
        "tip_culture": "Small tips appreciated for massage and guides",
        "payment_tip": "Carry THB cash for indie cafes, songthaews, and night markets",
        "entry_link_label": "Thailand Digital Arrival Card (TDAC)",
        "entry_link_url": "https://tdac.immigration.go.th/",
        "safety_notes": [
            "Monitor AQI/PM2.5 levels during February~April burning season",
            "Wear a helmet if renting a scooter (international motorcycle permit required)",
        ],
    },
    "th-phuket": {
        "language": "Thai",
        "tap_water": "Drink bottled water only",
        "tip_culture": "Small tips customary for resort porters, spas, and boat crews",
        "payment_tip": "Resorts and malls accept cards; keep THB cash for markets, Smart Bus, and boat tours",
        "entry_link_label": "Thailand Digital Arrival Card (TDAC)",
        "entry_link_url": "https://tdac.immigration.go.th/",
        "safety_notes": [
            "Respect red beach flags during May~October monsoon rip currents",
            "Compare Grab/Bolt fares before booking local taxis",
        ],
    },
    "sg-singapore": {
        "language": "English, Mandarin, Malay, Tamil",
        "tap_water": "Safe to drink (high water quality)",
        "tip_culture": "No tipping (restaurants add 10% service charge + GST)",
        "payment_tip": "Contactless credit cards and mobile wallets work nearly everywhere including MRT and buses",
        "entry_link_label": "SG Arrival Card (ICA)",
        "entry_link_url": "https://eservices.ica.gov.sg/sgarrivalcard/",
        "safety_notes": [
            "Vaping is strictly illegal; littering and eating on MRT carry heavy fines",
            "Expect high humidity and sudden tropical rain showers",
        ],
    },
    "ph-cebu": {
        "language": "English, Filipino (Cebuano)",
        "tap_water": "Drink bottled water only",
        "tip_culture": "Small tips customary for spas, guides, and porters (PHP 50~100)",
        "payment_tip": "Cards work at resorts and malls; bring PHP cash for local eateries and island tours",
        "entry_link_label": "Philippines eTravel",
        "entry_link_url": "https://etravel.gov.ph/",
        "safety_notes": [
            "Keep valuables secure in crowded markets and downtown streets",
            "Use Grab or resort-arranged vehicles for transfers",
        ],
    },
    "id-bali": {
        "language": "Indonesian, English",
        "tap_water": "Do not drink (use bottled water for brushing teeth too)",
        "tip_culture": "Many restaurants include service; small tips appreciated for drivers and spas",
        "payment_tip": "Cards work at cafes, resorts, and Grab/Gojek; carry IDR cash for small warungs and temples",
        "entry_link_label": "All Indonesia Arrival Portal",
        "entry_link_url": "https://allindonesia.imigrasi.go.id/",
        "safety_notes": [
            "Only drink sealed bottled water to prevent Bali Belly",
            "Check Nyepi (Day of Silence) dates in March when the island and airport close for 24 hours",
        ],
    },
    "my-kotakinabalu": {
        "language": "Malay, English",
        "tap_water": "Drink bottled water only",
        "tip_culture": "Tipping not expected",
        "payment_tip": "Grab with card is cheap and easy; bring MYR cash for night markets and island hopping",
        "entry_link_label": "Malaysia Digital Arrival Card (MDAC)",
        "entry_link_url": "https://imigresen-online.imi.gov.my/mdac/main",
        "safety_notes": [
            "Check official government advisories for eastern Sabah coastal islands",
            "Bring insect repellent for evening river cruises",
        ],
    },
    "my-kualalumpur": {
        "language": "Malay, English",
        "tap_water": "Drink bottled water only",
        "tip_culture": "Tipping not expected (restaurants may add 10% service charge)",
        "payment_tip": "Grab and malls accept cards; keep MYR cash for night markets and hawker stalls",
        "entry_link_label": "Malaysia Digital Arrival Card (MDAC)",
        "entry_link_url": "https://imigresen-online.imi.gov.my/mdac/main",
        "safety_notes": [
            "Keep bags secure against snatch theft along busy roadside sidewalks",
            "Carry a compact umbrella for afternoon rain showers",
        ],
    },
    "fr-paris": {
        "language": "French",
        "tap_water": "Safe to drink (mineral-rich; bottled optional)",
        "tip_culture": "Service included (round up or leave EUR 1~2 if happy)",
        "payment_tip": "Contactless cards and Apple/Google Pay accepted almost everywhere",
        "entry_link_label": "EU EES Official Guide",
        "entry_link_url": "https://travel-europe.europa.eu/ees_en",
        "safety_notes": [
            "Watch closely for pickpockets on RER B, Metro, and near Eiffel Tower/Louvre",
            "Ignore petition scammers and bracelet vendors around Sacre-Coeur",
        ],
    },
    "gb-london": {
        "language": "English",
        "tap_water": "Safe to drink (hard water; bottled optional)",
        "tip_culture": "Check bill for optional 12.5% service charge before tipping extra",
        "payment_tip": "Nearly cashless; tap contactless card or phone on all Tube, buses, and shops",
        "entry_link_label": "UK Government ETA",
        "entry_link_url": "https://www.gov.uk/eta",
        "safety_notes": [
            "Keep phones secure near busy curbs to prevent bike snatch theft",
            "Carry a compact umbrella for changeable weather",
        ],
    },
    "it-rome": {
        "language": "Italian",
        "tap_water": "Safe to drink (free public nasoni fountains throughout city)",
        "tip_culture": "Coperto (cover charge) applies; tipping not required",
        "payment_tip": "Cards widely accepted; keep small Euro cash for city tax and gelato",
        "entry_link_label": "EU EES Official Guide",
        "entry_link_url": "https://travel-europe.europa.eu/ees_en",
        "safety_notes": [
            "Guard wallets and bags carefully at Termini Station, Metro, and Trevi Fountain",
            "Use official white licensed taxis with fixed airport flat rates",
        ],
    },
    "es-barcelona": {
        "language": "Spanish, Catalan",
        "tap_water": "Mineral-heavy; bottled water recommended",
        "tip_culture": "Optional (small change for good service)",
        "payment_tip": "Contactless cards and Apple/Google Pay accepted nearly everywhere",
        "entry_link_label": "EU EES Official Guide",
        "entry_link_url": "https://travel-europe.europa.eu/ees_en",
        "safety_notes": [
            "High pickpocket risk on La Rambla, Metro, and Barceloneta Beach",
            "Never leave phones on outdoor restaurant tables or bags on chair backs",
        ],
    },
    "ch-interlaken": {
        "language": "German, French, Italian",
        "tap_water": "Safe to drink (clean Alpine water)",
        "tip_culture": "Service included (tipping not required)",
        "payment_tip": "Cards and SBB app work everywhere; always pay in CHF instead of EUR",
        "entry_link_label": "EU EES Official Guide",
        "entry_link_url": "https://travel-europe.europa.eu/ees_en",
        "safety_notes": [
            "Verify your eSIM covers Switzerland (many EU plans exclude it)",
            "Pack warm layers for high alpine peaks even in summer",
        ],
    },
    "cz-prague": {
        "language": "Czech",
        "tap_water": "Safe to drink",
        "tip_culture": "5~10% customary for good restaurant service",
        "payment_tip": "Cards widely accepted; always choose CZK (not EUR) on terminals and ATMs",
        "entry_link_label": "EU EES Official Guide",
        "entry_link_url": "https://travel-europe.europa.eu/ees_en",
        "safety_notes": [
            "Validate paper transit tickets before boarding trams or Metro",
            "Avoid street currency exchange booths with high hidden spreads",
        ],
    },
    "de-frankfurt": {
        "language": "German",
        "tap_water": "Safe to drink (mineral-rich; bottled optional)",
        "tip_culture": "Round up 5~10% directly when paying at sit-down restaurants",
        "payment_tip": "Cards work in most places, though some bakeries and taverns prefer Euro cash",
        "entry_link_label": "EU EES Official Guide",
        "entry_link_url": "https://travel-europe.europa.eu/ees_en",
        "safety_notes": [
            "Stay alert around Frankfurt Hauptbahnhof (Bahnhofsviertel) late at night",
            "Retail stores are generally closed on Sundays",
        ],
    },
    "tr-istanbul": {
        "language": "Turkish",
        "tap_water": "Drink bottled water only",
        "tip_culture": "5~10% appreciated at sit-down restaurants",
        "payment_tip": "Cards widely accepted; confirm menu prices upfront as inflation shifts rates",
        "entry_link_label": "Turkiye Visa Information (MFA)",
        "entry_link_url": "https://www.mfa.gov.tr/visa-information-for-foreigners.en.mfa",
        "safety_notes": [
            "Use BiTaksi/Uber or verify taxi meters are running",
            "Dress modestly when visiting active mosques",
        ],
    },
    "us-newyork": {
        "language": "English",
        "tap_water": "Safe to drink",
        "tip_culture": "18~20% pre-tax tipping expected at sit-down restaurants",
        "payment_tip": "Contactless cards and Apple/Google Pay work everywhere including OMNY subway gates",
        "entry_link_label": "US CBP ESTA Portal",
        "entry_link_url": "https://esta.cbp.dhs.gov/",
        "safety_notes": [
            "Stay alert on late-night subways and stand back from platform edges",
            "Use official yellow taxis or Uber/Lyft at airports",
        ],
    },
    "us-la": {
        "language": "English",
        "tap_water": "Safe to drink (bottled optional)",
        "tip_culture": "18~20% tipping expected at sit-down restaurants",
        "payment_tip": "Cards and mobile wallets accepted almost everywhere",
        "entry_link_label": "US CBP ESTA Portal",
        "entry_link_url": "https://esta.cbp.dhs.gov/",
        "safety_notes": [
            "Never leave valuables visible inside parked rental cars",
            "Avoid walking alone in unfamiliar areas like Skid Row after dark",
        ],
    },
    "us-hawaii": {
        "language": "English",
        "tap_water": "Safe to drink",
        "tip_culture": "18~20% at restaurants; USD 2~5/night customary for housekeeping",
        "payment_tip": "Cards and Apple/Google Pay accepted almost everywhere",
        "entry_link_label": "US CBP ESTA Portal",
        "entry_link_url": "https://esta.cbp.dhs.gov/",
        "safety_notes": [
            "Never leave bags inside parked cars at beach lookouts or trailheads",
            "Use reef-safe mineral sunscreen and check ocean surf warnings",
        ],
    },
    "gu-guam": {
        "language": "English",
        "tap_water": "Mineral-heavy; bottled water recommended",
        "tip_culture": "10~15% at restaurants (check if service charge is already included)",
        "payment_tip": "Cards accepted widely; carry small USD bills for tips and night markets",
        "entry_link_label": "US CBP G-CNMI ETA",
        "entry_link_url": "https://g-cnmi-eta.cbp.dhs.gov/",
        "safety_notes": [
            "Strong ocean currents outside reef breaks; heed lifeguard advisories",
            "Never leave valuables visible in parked rental cars",
        ],
    },
    "ca-vancouver": {
        "language": "English, French",
        "tap_water": "Safe to drink (clean mountain water)",
        "tip_culture": "15~20% customary at sit-down restaurants",
        "payment_tip": "Contactless cards and mobile wallets work everywhere including SkyTrain",
        "entry_link_label": "Canada eTA Official",
        "entry_link_url": "https://www.canada.ca/en/immigration-refugees-citizenship/services/visit-canada/eta.html",
        "safety_notes": [
            "Use extra caution around East Hastings Street in Downtown Eastside",
            "Pack waterproof rain gear from October through March",
        ],
    },
    "au-sydney": {
        "language": "English",
        "tap_water": "Safe to drink",
        "tip_culture": "No tipping (10~15% weekend/holiday surcharges common)",
        "payment_tip": "Tap contactless cards directly on all trains, buses, ferries, and shops",
        "entry_link_label": "Australian ETA (Home Affairs)",
        "entry_link_url": "https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/electronic-travel-authority-601",
        "safety_notes": [
            "Swim only between the red and yellow lifeguard flags at ocean beaches",
            "Wear SPF 50+ sunscreen due to intense UV radiation",
        ],
    },
    "au-melbourne": {
        "language": "English",
        "tap_water": "Safe to drink",
        "tip_culture": "No tipping (10~15% weekend/holiday surcharges common)",
        "payment_tip": "Cards work everywhere; buy a myki card for transit outside the Free Tram Zone",
        "entry_link_label": "Australian ETA (Home Affairs)",
        "entry_link_url": "https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/electronic-travel-authority-601",
        "safety_notes": [
            "Dress in layers for rapid weather swings",
            "Always tap myki when traveling outside the CBD Free Tram Zone",
        ],
    },
    "nz-auckland": {
        "language": "English, Maori",
        "tap_water": "Safe to drink",
        "tip_culture": "No tipping",
        "payment_tip": "Cards widely accepted (small PayWave surcharge at some merchants)",
        "entry_link_label": "Immigration NZ (NZeTA)",
        "entry_link_url": "https://www.immigration.govt.nz/visas/new-zealand-electronic-travel-authority-nzeta/",
        "safety_notes": [
            "Declare all food, plant items, and outdoor gear on the New Zealand Traveller Declaration (NZTD)",
            "Drive on the left if renting a car",
        ],
    },
    "ae-dubai": {
        "language": "Arabic, English",
        "tap_water": "Bottled water recommended",
        "tip_culture": "Around 10% customary at sit-down restaurants",
        "payment_tip": "Cards and Apple/Google Pay accepted nearly everywhere; Nol card for Metro",
        "entry_link_label": "Visit Dubai Official",
        "entry_link_url": "https://www.visitdubai.com/en",
        "safety_notes": [
            "Check latest government travel advisories before departure",
            "Respect local dress codes and laws regarding alcohol and public conduct",
        ],
    },
    "kr-seoul": {
        "language": "Korean",
        "tap_water": "Safe to drink (filtered/bottled water commonly used)",
        "tip_culture": "No tipping",
        "payment_tip": "Credit cards work almost everywhere; carry KRW cash to top up T-money transit cards",
        "entry_link_label": "Korea K-ETA Official",
        "entry_link_url": "https://www.k-eta.go.kr/portal/apply/index.do?locale=EN",
        "safety_notes": [
            "Download Naver Map or KakaoMap (English supported) for accurate walking and transit routing",
            "Check K-ETA eligibility or temporary exemption status before boarding",
        ],
    },
}

SOURCES_EN = (
    ("Open-Meteo — Weather and Air Quality", "https://open-meteo.com/"),
    ("ExchangeRate-API — Currency Exchange Rates", "https://www.exchangerate-api.com/"),
    ("U.S. Department of State — Travel Advisories", US_ADVISORIES_URL),
    ("Korea MOFA 0404 — Travel Alerts", MOFA_URL),
    ("Nager.Date — Public Holidays", "https://date.nager.at/"),
    ("Travelpayouts (Aviasales) — Flight Price Reference", "https://www.travelpayouts.com/"),
)


def _sec(heading: str, text: str, *links: tuple[str, str]) -> dict[str, Any]:
    return {"heading": heading, "text": text, "links": links}


POLICIES_EN: dict[str, dict[str, Any]] = {
    "about": {
        "heading": "About TripWiki",
        "description": "Purpose, editorial standards, and contact information for TripWiki.",
        "sections": (
            _sec(
                "What TripWiki provides",
                "TripWiki compares time difference, weather, air quality, exchange rates, power plugs and voltage, public holidays, flight price trends, and travel advisories between your origin and 40 global destinations in one lightweight briefing.",
            ),
            _sec(
                "Editorial standards",
                "We separate automated API snapshots from manually reviewed facts. Entry requirements vary by passport nationality and trip purpose, so always verify directly with official government portals.",
                ("Data Sources and Update Policy", "/sources"),
            ),
            _sec(
                "Feedback and corrections",
                "Report outdated information or bugs via our GitHub repository. Include the city URL, the item to update, and an official source link. Do not post passport numbers or private booking details.",
                ("GitHub Issues and Feedback", ISSUES_URL),
            ),
        ),
    },
    "sources": {
        "heading": "Data Sources and Update Policy",
        "description": "Data providers, daily cache schedules, realtime refresh limits, and correction guidelines for TripWiki.",
        "sections": (
            _sec(
                "Data providers",
                "Weather, exchange rates, public holidays, flight reference fares, and travel advisories are collected from the official providers listed below.",
                *SOURCES_EN,
            ),
            _sec(
                "Cache schedule and freshness",
                "Automated snapshots run daily at 06:30 KST (21:30 UTC) and are served cache-first for fast page loads. On-demand weather and FX refresh endpoints enforce per-client and global rate limits plus cooldowns, always falling back to the last good snapshot with its timestamp.",
            ),
            _sec(
                "Spot an error?",
                "Before booking or departing, always confirm entry requirements and safety advisories with official government agencies. To suggest a fix, open an issue with an official reference.",
                ("Report an Issue (GitHub)", ISSUES_URL),
            ),
        ),
    },
    "privacy": {
        "heading": "Privacy Policy",
        "description": "Browser local storage, server requests, analytics, affiliate scripts, and ad cookies on TripWiki.",
        "sections": (
            _sec(
                "Data stored in your browser",
                "TripWiki stores your selected language, origin country, destination, favorites, dashboard layout, and packing checklist items in browser localStorage. Nothing is synced across devices and you can clear site storage in your browser settings at any time.",
            ),
            _sec(
                "Server requests and personal data",
                "TripWiki has no user accounts and does not collect or store names, email addresses, or passport numbers. Requests to briefing endpoints only include the destination ID, origin code, and language preference. Standard web server and CDN logs may temporarily retain IP addresses for security and reliability.",
            ),
            _sec(
                "Analytics",
                "When enabled, TripWiki uses Google Analytics 4 and Microsoft Clarity to understand feature usage and improve performance. Custom checklist items are masked from session recordings. You can block analytics cookies via your browser settings.",
                ("Google Analytics Privacy", "https://support.google.com/analytics/answer/6004245?hl=en"),
                ("Microsoft Privacy Statement", "https://www.microsoft.com/en-us/privacy/privacystatement"),
            ),
            _sec(
                "Affiliate links and scripts",
                "TripWiki loads the Travelpayouts Drive script (Go Travel Un Limited) and includes affiliate links to travel partners (such as Airalo, Klook, Kiwitaxi, and Aviasales), Amazon Associates (when configured), and Coupang Partners (on Korean pages). Clicking an affiliate link may allow the partner to set cookies to attribute bookings or purchases.",
                ("Travelpayouts Privacy Policy", "https://support.travelpayouts.com/hc/en-us/articles/4408491722898-Privacy-Policy"),
            ),
            _sec(
                "Advertising cookies",
                "If Google AdSense is enabled, Google and its partners may use cookies to serve and measure ads in accordance with applicable regional consent requirements.",
                ("How Google uses cookies in advertising", "https://policies.google.com/technologies/ads?hl=en"),
                ("Google Ad Settings", "https://myadcenter.google.com/"),
            ),
            _sec("Contact", "See About TripWiki for how to submit inquiries.", ("About TripWiki", "/about")),
        ),
    },
    "terms": {
        "heading": "Terms of Use and Affiliate Disclosure",
        "description": "Reference-only travel briefing terms and affiliate commission disclosures for TripWiki.",
        "sections": (
            _sec(
                "Reference information only",
                "TripWiki is a travel planning reference tool and does not constitute legal, immigration, or medical advice. Entry rules depend on your passport, purpose, length of stay, and transit countries.",
            ),
            _sec(
                "Verify before travel",
                "Schedules, fares, exchange rates (mid-market reference excluding bank/card spreads), and advisories can change without notice. Confirm final requirements with official embassies, airlines, and government portals.",
                ("Data Sources", "/sources"),
            ),
            _sec(
                "Travel affiliate disclosures (Travelpayouts)",
                "Links to travel services including flights, eSIMs, tours, and airport transfers may be Travelpayouts affiliate links. TripWiki may earn a commission if you book or purchase through them at no extra cost to you.",
            ),
            _sec(
                "Shopping affiliate disclosures (Amazon Associates & Coupang Partners)",
                "As an Amazon Associate (when enabled on English pages) and Coupang Partners participant (on Korean pages), TripWiki may earn from qualifying purchases. Prices, availability, and delivery terms are governed by the respective merchant.",
            ),
        ),
    },
}


def localize_origin(origin: dict[str, Any], lang: Lang = "ko") -> dict[str, Any]:
    out = dict(origin)
    out["city_en"] = ORIGIN_CITY_EN.get(origin["code"], origin["name_en"])
    out["currency_name_en"] = CURRENCY_NAME_EN.get(origin["currency_code"], origin["currency_code"])
    return out


def localize_destination(dest: dict[str, Any], lang: Lang = "ko") -> dict[str, Any]:
    out = dict(dest)
    out["region_en"] = REGION_EN.get(dest["region"], dest["region"])
    out["currency_name_en"] = CURRENCY_NAME_EN.get(dest["currency_code"], dest["currency_code"])
    if lang == "en":
        en = DEST_ESSENTIALS_EN.get(dest["id"])
        if en:
            out["language"] = en["language"]
            out["tap_water"] = en["tap_water"]
            out["tip_culture"] = en["tip_culture"]
            out["payment_tip"] = en["payment_tip"]
            out["entry_link_label"] = en["entry_link_label"]
            out["entry_link_url"] = en["entry_link_url"]
            out["safety_notes"] = list(en["safety_notes"])
    return out


def localize_advisory(advisory: dict[str, Any], lang: Lang = "ko") -> dict[str, Any]:
    out = dict(advisory)
    us_level = advisory.get("us_level")
    us_state = advisory.get("us_state")
    if us_state == "not_applicable":
        out["us_label"] = "U.S. Domestic / Territory" if lang == "en" else "미국 본토/자치령 (국무부 해외경보 대상 외)"
    elif us_level in US_ADVISORY_LEVELS_EN:
        out["us_label"] = US_ADVISORY_LEVELS_EN[int(us_level)]
    else:
        out["us_label"] = "Check U.S. State Dept Advisory" if lang == "en" else "미국 국무부 경보 원문 확인"

    if lang == "en":
        mofa_state = advisory.get("mofa_state")
        mofa_level = advisory.get("mofa_level")
        if mofa_state == "available" and mofa_level in MOFA_LEVELS_EN:
            out["mofa_label_en"] = f"Korea MOFA {MOFA_LEVELS_EN[int(mofa_level)]}"
        elif mofa_state == "regional":
            out["mofa_label_en"] = "Regional / Special Alert (check official map)"
        elif mofa_state == "no_records":
            out["mofa_label_en"] = "No active MOFA alerts reported"
        elif mofa_state == "not_configured":
            out["mofa_label_en"] = "MOFA live feed not configured"
        else:
            out["mofa_label_en"] = "Check official travel advisories"
    return out


def localize_holiday_source(src: dict[str, str] | None, country_code: str, lang: Lang = "ko") -> dict[str, str] | None:
    if not src:
        return None
    if lang == "en":
        return {
            **src,
            "label": HOLIDAY_SOURCES_EN.get(country_code, src["label"]),
        }
    return src

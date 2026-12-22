"""City-level public holiday view: regional filtering and Korean display names.

Nager.Date returns country-wide lists that also contain state/canton-only
holidays (``global: false`` + ``counties``). Each city maps to its ISO 3166-2
subdivision so only holidays that actually apply there are shown. Cities
without an entry only see nationwide holidays.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any
from zoneinfo import ZoneInfo

MAX_UPCOMING = 5

# ISO 3166-2 subdivision used by Nager.Date ``counties`` for each city.
CITY_SUBDIVISIONS: dict[str, str] = {
    "us-newyork": "US-NY",
    "us-la": "US-CA",
    "us-hawaii": "US-HI",
    "gb-london": "GB-ENG",
    "de-frankfurt": "DE-HE",
    "es-barcelona": "ES-CT",
    "ch-interlaken": "CH-BE",
    "ca-vancouver": "CA-BC",
    "au-sydney": "AU-NSW",
    "au-melbourne": "AU-VIC",
    "nz-auckland": "NZ-AUK",
}

TENTATIVE_SUFFIX = " (Tentative Date)"

# Korean names keyed by Nager English ``name``; shared across countries.
NAME_KO: dict[str, str] = {
    "New Year's Day": "새해 첫날",
    "Christmas Eve": "크리스마스이브",
    "Christmas Day": "크리스마스",
    "Boxing Day": "박싱 데이",
    "St. Stephen's Day": "성 스테파노 축일",
    "Good Friday": "성금요일",
    "Maundy Thursday": "성목요일",
    "Holy Saturday": "성토요일",
    "Easter Sunday": "부활절",
    "Easter Monday": "부활절 월요일",
    "Ascension Day": "예수 승천일",
    "Whit Monday": "성령강림 월요일",
    "Corpus Christi": "성체 성혈 대축일",
    "Assumption": "성모 승천 대축일",
    "Assumption Day": "성모 승천 대축일",
    "All Saints Day": "모든 성인의 날",
    "All Saints' Day": "모든 성인의 날",
    "Immaculate Conception": "성모 무염시태 대축일",
    "Epiphany": "공현절",
    "Labour Day": "노동절",
    "International Workers Day": "노동절",
    "Independence Day": "독립기념일",
    "National Day": "국경일",
    "Republic Day": "공화국의 날",
    "Liberation Day": "해방기념일",
    "Constitution Day": "제헌절",
    "Thanksgiving": "추수감사절",
    "Thanksgiving Day": "추수감사절",
    "King's Birthday": "국왕 탄신일",
    "Anzac Day": "안작 데이",
    "Chinese New Year": "설날 (춘절)",
    "Lunar New Year": "설날",
    "Dragon Boat Festival": "단오절",
    "Mid-Autumn Festival": "중추절",
    "Buddha's Birthday": "부처님 오신 날",
    "Victory Day": "전승기념일",
}

# Country-specific names that differ from (or are missing in) NAME_KO.
COUNTRY_NAME_KO: dict[str, dict[str, str]] = {
    "JP": {
        "New Year's Day": "새해 첫날 (설날)",
        "Coming of Age Day": "성년의 날",
        "Foundation Day": "건국기념일",
        "The Emperor's Birthday": "일왕 탄생일",
        "Vernal Equinox Day": "춘분",
        "Shōwa Day": "쇼와의 날",
        "Constitution Memorial Day": "헌법기념일",
        "Greenery Day": "녹색의 날",
        "Children's Day": "어린이날",
        "Marine Day": "바다의 날",
        "Mountain Day": "산의 날",
        "Respect for the Aged Day": "경로의 날",
        "Autumnal Equinox Day": "추분",
        "Sports Day": "스포츠의 날",
        "Culture Day": "문화의 날",
        "Labour Thanksgiving Day": "근로감사의 날",
    },
    "CN": {
        "Chinese New Year (Spring Festival)": "춘절 (설날)",
        "National Day": "국경절",
    },
    "HK": {
        "Lunar New Year": "음력 설날",
        "Second day of Lunar New Year": "음력 설 둘째 날",
        "Third day of Lunar New Year": "음력 설 셋째 날",
        "Holy Saturday": "성금요일 다음 날",
        "Ching Ming Festival": "청명절",
        "Buddha's Birthday": "석가탄신일",
        "Hong Kong Special Administrative Region Establishment Day": "홍콩 특별행정구 수립 기념일",
        "Day following the Mid-Autumn Festival": "중추절 다음 날",
        "National Day": "중국 국경절",
        "Chung Yeung Festival": "중양절",
    },
    "KR": {
        "Independence Movement Day": "삼일절",
        "Children's Day": "어린이날",
        "Memorial Day": "현충일",
        "Liberation Day": "광복절",
        "Chuseok": "추석",
        "National Foundation Day": "개천절",
        "Hangul Day": "한글날",
        "Local Election Day": "지방선거일",
    },
    "VN": {
        "Reunification Day": "남부 해방 통일의 날",
    },
    "PH": {
        "Day of Valor": "용맹의 날",
        "Ninoy Aquino Day": "니노이 아키노의 날",
        "National Heroes Day": "국가 영웅의 날",
        "All Saints' Day Eve": "모든 성인의 날 전날",
        "Bonifacio Day": "보니파시오의 날",
        "Feast of the Immaculate Conception of Mary": "성모 무염시태 대축일",
        "Rizal Day": "리살의 날",
        "Last Day of The Year": "한 해의 마지막 날",
    },
    "SG": {
        "Hari Raya Puasa": "하리 라야 푸아사 (라마단 종료)",
        "Hari Raya Haji": "하리 라야 하지 (희생제)",
        "Vesak Day": "베삭 데이 (석가탄신일)",
        "Deepavali": "디파발리 (빛의 축제)",
    },
    "ID": {
        "Pancasila Day": "판차실라의 날",
    },
    "TR": {
        "Eid al-Fitr First Day": "라마단 바이람 1일차",
        "Eid al-Fitr Second Day": "라마단 바이람 2일차",
        "Eid al-Fitr Third Day": "라마단 바이람 3일차",
        "Eid al-Adha First Day": "쿠르반 바이람 1일차",
        "Eid al-Adha Second Day": "쿠르반 바이람 2일차",
        "Eid al-Adha Third Day": "쿠르반 바이람 3일차",
        "Eid al-Adha Fourth Day": "쿠르반 바이람 4일차",
        "National Independence & Children's Day": "국가주권과 어린이의 날",
        "Atatürk Commemoration & Youth Day": "아타튀르크 기념 및 청소년 체육의 날",
        "Democracy and National Unity Day": "민주주의와 국민 통합의 날",
        "Republic Day": "공화국 선포 기념일",
    },
    "US": {
        "Martin Luther King, Jr. Day": "마틴 루서 킹 데이",
        "Presidents Day": "대통령의 날",
        "Memorial Day": "메모리얼 데이 (현충일)",
        "Juneteenth National Independence Day": "준틴스 (노예해방 기념일)",
        "Columbus Day": "콜럼버스 데이",
        "Indigenous Peoples' Day": "원주민의 날",
        "Veterans Day": "재향군인의 날",
    },
    "CA": {
        "Family Day": "가족의 날",
        "Victoria Day": "빅토리아 데이",
        "Canada Day": "캐나다 데이",
        "British Columbia Day": "브리티시컬럼비아 데이",
        "National Day for Truth and Reconciliation": "진실과 화해의 날",
        "Remembrance Day": "현충일",
    },
    "GB": {
        "St. Stephen's Day": "박싱 데이",
        "Early May Bank Holiday": "5월 초 뱅크 홀리데이",
        "Spring Bank Holiday": "봄 뱅크 홀리데이",
        "Summer Bank Holiday": "여름 뱅크 홀리데이",
    },
    "AU": {
        "St. Stephen's Day": "박싱 데이",
        "Holy Saturday": "부활절 전날",
        "Australia Day": "호주의 날",
    },
    "NZ": {
        "Day after New Year's Day": "새해 다음 날",
        "Auckland Anniversary Day": "오클랜드 기념일",
        "Waitangi Day": "와이탕이 데이 (건국기념일)",
        "Matariki": "마타리키 (마오리 새해)",
    },
    "FR": {
        "Victory in Europe Day": "제2차 세계대전 전승기념일",
        "Bastille Day": "프랑스 혁명기념일",
        "Armistice Day": "제1차 세계대전 휴전기념일",
    },
    "DE": {
        "St. Stephen's Day": "성탄절 둘째 날",
        "German Unity Day": "독일 통일의 날",
    },
    "CH": {
        "St. Berchtold's Day": "베르히톨트의 날",
        "Swiss National Day": "스위스 건국기념일",
    },
    "CZ": {
        "St. Stephen's Day": "성탄절 둘째 날",
        "Liberation Day": "전승기념일",
        "Saints Cyril and Methodius Day": "성 키릴로스와 메토디오스의 날",
        "Jan Hus Day": "얀 후스 기념일",
        "St. Wenceslas Day": "성 바츨라프의 날",
        "Independent Czechoslovak State Day": "체코슬로바키아 독립기념일",
        "Struggle for Freedom and Democracy Day": "자유와 민주주의 투쟁의 날",
    },
    "ES": {
        "St. John's Day": "산 조안 (성 요한 축일)",
        "National Day of Catalonia": "카탈루냐의 날",
        "National Day of Spain": "스페인 국경일",
        "Constitution Day": "헌법의 날",
    },
    "IT": {
        "Assumption Day": "페라고스토 (성모 승천 대축일)",
        "St. Francis of Assisi's Day": "아시시의 성 프란치스코 축일",
    },
}


def korean_name(country_code: str, name: str | None) -> str | None:
    """Korean display name, or None so callers fall back to the English name."""
    if not name:
        return None
    base, tentative = name, False
    if base.endswith(TENTATIVE_SUFFIX):
        base, tentative = base[: -len(TENTATIVE_SUFFIX)], True
    ko = COUNTRY_NAME_KO.get(country_code, {}).get(base) or NAME_KO.get(base)
    if ko and tentative:
        ko += " (예정)"
    return ko


def applies_to_city(holiday: dict[str, Any], subdivision: str | None) -> bool:
    types = holiday.get("types")
    if types and "Public" not in types:
        return False
    if holiday.get("global", True):
        return True
    return bool(subdivision) and subdivision in (holiday.get("counties") or [])


def city_today(timezone: str | None) -> date:
    try:
        return datetime.now(ZoneInfo(timezone)).date() if timezone else date.today()
    except Exception:
        return date.today()


def city_holidays(
    dest: dict[str, Any], stored: list[dict[str, Any]], today: date | None = None
) -> list[dict[str, Any]]:
    """Upcoming holidays that apply to ``dest``, with ``name_ko`` added.

    Consecutive days sharing a Korean name (e.g. a 9-day Spring Festival break)
    collapse into one item with ``end_date``, so a long break uses one slot.
    """
    today_iso = (today or city_today(dest.get("timezone"))).isoformat()
    subdivision = CITY_SUBDIVISIONS.get(dest["id"])
    seen: set[tuple[str, str]] = set()
    result: list[dict[str, Any]] = []
    for h in sorted(stored, key=lambda h: h.get("date") or ""):
        day = h.get("date") or ""
        if day < today_iso or not applies_to_city(h, subdivision):
            continue
        key = (day, h.get("name") or h.get("localName") or "")
        if key in seen:
            continue
        seen.add(key)
        name_ko = h.get("name_ko") or korean_name(dest["country_code"], h.get("name"))
        last = result[-1] if result else None
        if last and name_ko and last["name_ko"] == name_ko and _next_day(last.get("end_date") or last["date"]) == day:
            last["end_date"] = day
            continue
        if len(result) >= MAX_UPCOMING:
            break
        result.append({
            "date": day,
            "localName": h.get("localName"),
            "name": h.get("name"),
            "name_ko": name_ko,
        })
    return result


def _next_day(iso: str) -> str:
    from datetime import timedelta
    return (date.fromisoformat(iso) + timedelta(days=1)).isoformat()


HOLIDAY_CAVEATS = {
    'MY': '말레이시아는 공식 연방·주별 공휴일 보강 준비 중입니다. 출발 전 현지 공식 달력을 별도 확인하세요.',
    'AE': '이슬람 명절은 월출 관측으로 확정되어 공식 달력에서 제외되어 있습니다. 방문 전 UAE 정부 최신 공지를 확인하세요.',
    'PH': '이슬람 명절은 별도 대통령 포고 후 추가됩니다.',
    'ID': '공동휴가(cuti bersama)는 제외되며, 이슬람 명절(예정) 날짜는 월출 관측에 따라 변동될 수 있습니다.',
}
HOLIDAY_CAVEATS_EN = {
    'MY': 'Malaysia federal and state public holiday supplements are not yet available. Check the official government calendar before traveling.',
    'AE': 'Islamic holidays are confirmed by moon sighting and omitted from the fixed feed. Check official UAE notices before your trip.',
    'PH': 'Islamic holidays are added by separate presidential proclamation.',
    'ID': 'Collective leave (cuti bersama) is excluded, and tentative Islamic holiday dates may shift with moon sighting.',
}
HOLIDAY_FAQS = [
    {'question': '해외여행 시 현지 대형 연휴(춘절·뗏·송끄란·골든위크)를 피해야 하는 이유는 무엇인가요?',
     'answer': '귀성객과 여행객이 몰려 열차와 숙소가 빨리 매진되거나 요금이 오를 수 있습니다. 꼭 피할 필요는 없지만, 일정이 겹치면 교통편을 먼저 예약하고 방문할 상점과 관공서의 휴무일을 확인하세요.'},
    {'question': '발리 녜피(침묵의 날)에는 공항과 상점이 실제로 문을 닫나요?',
     'answer': '녜피에는 통상 발리 공항의 정기 여객편 운항이 약 24시간 중단되고 대부분의 상점이 쉽니다. 외출도 제한되므로 항공사와 숙소에 당해 연도 운항 중단 시간, 체크인과 식사 가능 여부를 확인하세요.'},
    {'question': 'UAE·필리핀·인도네시아의 이슬람 명절이 (예정)이거나 제외된 이유는 무엇인가요?',
     'answer': '월출 관측이나 정부의 별도 발표로 날짜가 확정되기 때문입니다. UAE의 관측 대상 명절은 공식 보강 목록에서 제외하고, 필리핀은 별도 대통령 포고를 기다립니다. 인도네시아의 예정일은 바뀔 수 있으므로 방문 전 최신 공지를 확인하세요.'},
    {'question': '같은 나라라도 도시마다 공휴일이 다른 경우가 있나요?',
     'answer': '네. 스페인의 카탈루냐나 호주의 빅토리아주처럼 지역에만 적용되는 휴일이 있습니다. 전국 휴일과 달리 지역 휴일에는 적용 도시를 따로 표시하므로 실제 방문 도시를 확인하세요.'},
]
HOLIDAY_FAQS_EN = [
    {'question': 'Why check major local holidays (Lunar New Year, Tet, Songkran, Golden Week) before booking?',
     'answer': 'Trains and hotels sell out quickly and prices often spike. If your dates overlap, book transport early and verify shop or attraction hours.'},
    {'question': 'Does Bali really close its airport and streets on Nyepi (Day of Silence)?',
     'answer': 'Yes. Scheduled passenger flights at Bali Airport typically halt for roughly 24 hours and outdoor movement is restricted. Confirm flight schedules and hotel dining in advance.'},
    {'question': 'Why are Islamic holidays in the UAE, Philippines, or Indonesia marked tentative or omitted?',
     'answer': 'Dates depend on moon sighting or official proclamations. Always verify the latest government notice closer to departure.'},
    {'question': 'Can holidays differ between cities in the same country?',
     'answer': 'Yes. Regional holidays such as Catalonia in Spain or Victoria in Australia apply only to specific cities, which are labeled separately.'},
]

_SUBDIVISION_LABELS = {'ES-CT': '카탈루냐', 'AU-VIC': '빅토리아주', 'AU-NSW': '뉴사우스웨일스주'}
_SUBDIVISION_LABELS_EN = {'ES-CT': 'Catalonia', 'AU-VIC': 'Victoria', 'AU-NSW': 'New South Wales'}


def _scope_label(city, lang: str = 'ko'):
    if lang == 'en':
        region = _SUBDIVISION_LABELS_EN.get(CITY_SUBDIVISIONS.get(city['id']))
        name = city.get('city_en') or city['city_ko']
        return f'{name} ({region})' if region else name
    region = _SUBDIVISION_LABELS.get(CITY_SUBDIVISIONS.get(city['id']))
    return f"{city['city_ko']}({region})" if region else city['city_ko']


def country_events(country, feed, reference_date, supplement_days, *, lang: str = 'ko'):
    """Build date intervals without the city widget's five-item limit.

    Coalesce duplicate names on one day before merging adjacent days. A
    regional break must not grow across days that apply to different cities.
    """
    code = country['country_code']
    cities = country['cities']
    until = date(reference_date.year + 1, 12, 31)
    days = {}
    for h in feed:
        try:
            day = date.fromisoformat(h['date'])
        except (KeyError, ValueError, TypeError):
            continue
        if not reference_date <= day <= until:
            continue
        applicable = {c['id'] for c in cities if applies_to_city(h, CITY_SUBDIVISIONS.get(c['id']))}
        en = h.get('name') or h.get('localName') or ''
        name = h.get('name_ko') or korean_name(code, en) or en
        if not name or not applicable:
            continue
        row = days.setdefault((name, day), {'ids': set(), 'national': False, 'tentative': False,
                                           'en': en, 'local': h.get('localName') or en})
        row['ids'].update(applicable)
        row['national'] |= bool(h.get('global', True))
        row['tentative'] |= '(예정)' in name or '(Tentative Date)' in en

    events = []
    for (name, day), row in sorted(days.items()):
        iso = day.isoformat()
        targets = [c for c in cities if c['id'] in row['ids']]
        if row['national']:
            scope = None
        elif lang == 'en':
            scope = ', '.join(_scope_label(c, 'en') for c in targets) + ' only'
        else:
            scope = ', '.join(_scope_label(c, 'ko') for c in targets) + ' 한정'
        label = country['source']['label'] if iso in supplement_days and country.get('source') else 'Nager.Date'
        prev = events[-1] if events else None
        if (prev and prev['name_ko'] == name and prev['scope_note'] == scope
                and _next_day(prev['end_date']) == iso):
            prev['end_date'] = iso
            prev['duration_days'] += 1
            prev['is_long_break'] = prev['duration_days'] >= 3
            prev['is_tentative'] |= row['tentative']
            if label not in prev['source_label'].split(' / '):
                prev['source_label'] += ' / ' + label
            continue
        events.append({
            'id': f'{code}:{iso}:{name}', 'country_code': code,
            'country_ko': country['country_ko'], 'country_en': country['country_en'],
            'flag': country['flag'], 'region': country['region'], 'region_en': country['region_en'],
            'start_date': iso, 'end_date': iso, 'month': iso[:7], 'duration_days': 1,
            'is_long_break': False, 'is_tentative': row['tentative'],
            'name_ko': name, 'local_name': row['local'], 'name_en': row['en'], 'scope_note': scope,
            'cities': targets, 'source_label': label,
        })
    return events


def calendar_state(code, events, stored_state):
    if events:
        return 'has_events'
    if code == 'MY' or stored_state == 'unsupported':
        return 'unsupported'
    if stored_state in ('has_events', 'confirmed_empty'):
        return 'confirmed_empty'
    return 'unavailable'

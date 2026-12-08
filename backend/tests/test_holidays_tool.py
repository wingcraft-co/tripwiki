"""Holiday calendar contract with a local SQLite fixture at a fixed KST date."""
import json
import re
import socket
from datetime import datetime, timezone
from html import escape

import pytest

from app import db, main
from app.holiday_supplements import VERIFIED_AT
from app.seed_data import DESTINATIONS

PATH = '/tools/holidays'
API = '/api' + PATH
BASE = 'https://example.test'


@pytest.fixture(autouse=True)
def environment(monkeypatch, tmp_path):
    class Clock(datetime):
        @classmethod
        def now(cls, tz=None):
            return cls(2026, 11, 30, 15, tzinfo=timezone.utc).astimezone(tz)

    def no_network(*args, **kwargs):
        pytest.fail('Holiday lookup must not open outbound connections')
    monkeypatch.setattr(socket.socket, 'connect', no_network)
    monkeypatch.setattr(main, 'datetime', Clock)
    monkeypatch.setattr(main, 'STATIC_DIR', tmp_path / 'no-build')
    monkeypatch.setenv('PUBLIC_BASE_URL', BASE)


def test_calendar_contract(api):
    data = api.get(API).json()
    assert data['reference_date'] == '2026-12-01' and data['last_sync_at'] is None
    assert data['freshness']['verified_at'] == VERIFIED_AT
    events, countries, s = data['events'], data['countries'], data['summary']
    assert len(countries) == s['total_countries'] == 24 and s['total_cities'] == 39
    assert s['covered_countries'] + s['unsupported_countries'] + s['unavailable_countries'] == 24
    assert s['total_events'] == len(events) == len({e['id'] for e in events})
    assert s['long_break_count'] == sum(e['is_long_break'] for e in events)
    assert s['months'] == sorted({e['start_date'][:7] for e in events})
    assert events == sorted(events, key=lambda e: (e['start_date'], e['country_ko'], e['name_ko']))
    assert countries == sorted(countries, key=lambda c: (not c['popular'], c['country_ko']))
    for c in countries:
        dests = [d for d in DESTINATIONS if d['country_code'] == c['country_code']]
        assert c['cities'] == [dict(id=d['id'], city_ko=d['city_name_ko'], city_url='/city/' + d['id']) for d in dests]
        assert c['popular'] == any(d['popular'] for d in dests)
        subset = [e for e in events if e['country_code'] == c['country_code']]
        assert len(subset) == c['event_count'] and c['long_break_count'] == sum(e['is_long_break'] for e in subset)
    for code, name, start, end, days in [
        ('CN', '춘절 연휴', '2027-02-05', '2027-02-13', 9), ('VN', '뗏 (설) 연휴', '2027-02-04', '2027-02-10', 7),
        ('TH', '송끄란', '2027-04-13', '2027-04-15', 3),
    ]:
        matches = [e for e in events if e['country_code'] == code and e['name_ko'] == name]
        assert len(matches) == 1
        e = matches[0]
        assert e['id'] == f'{code}:{start}:{name}'
        assert (e['start_date'], e['end_date'], e['duration_days'], e['is_long_break']) == (start, end, days, True)
    assert any(e['country_code'] == 'ID' and e['is_tentative'] and '(예정)' in e['name_ko'] for e in events)


def test_empty_states_and_caveats(api):
    def countries():
        return {c['country_code']: c for c in api.get(API).json()['countries']}
    initial = countries()
    assert initial['MY']['holiday_state'] == 'unsupported'
    for code, warning in [('MY', '공식 연방·주별'), ('AE', '월출 관측'), ('PH', '별도 대통령 포고'), ('ID', 'cuti bersama')]:
        assert warning in initial[code]['caveat']
    assert initial['GB']['holiday_state'] == 'unavailable'
    for state in ['unsupported', 'confirmed_empty', 'has_events']:
        db.upsert_holidays('MY', [], state)
        assert countries()['MY']['holiday_state'] == 'unsupported'
    db.upsert_holidays('AU', [{'date': '2025-01-01', 'name': 'Old'}], 'has_events')
    db.upsert_holidays('GB', [], 'unsupported')
    db.upsert_holidays('FR', [], 'confirmed_empty')
    after = countries()
    assert after['GB']['holiday_state'] == 'unsupported'
    assert after['FR']['holiday_state'] == after['AU']['holiday_state'] == 'confirmed_empty'


def test_region_dates_and_overlapping_names(api):
    def regional(day, region, name):
        return {'date': day, 'name': name, 'global': False, 'counties': [region]}
    name = 'Local Festival (Tentative Date)'
    db.upsert_holidays('AU', [regional('2026-12-01', 'AU-VIC', name), regional('2026-12-02', 'AU-VIC', name),
        regional('2026-12-01', 'AU-VIC', 'Another Holiday'), regional('2026-12-02', 'AU-VIC', name),
        regional('2026-12-03', 'AU-NSW', name), regional('2026-11-30', 'AU-VIC', name),
        regional('2027-12-31', 'AU-VIC', 'Last'), regional('2028-01-01', 'AU-VIC', 'Next'),
        regional('2027-02-01', 'AU-QLD', 'Unrelated')], 'has_events')
    db.upsert_holidays('ES', [regional('2027-09-11', 'ES-CT', 'National Day of Catalonia')], 'has_events')
    events = api.get(API).json()['events']
    au = [e for e in events if e['country_code'] == 'AU']
    assert len(au) == 4 and au[-1]['end_date'] == '2027-12-31'
    mel, syd = [e for e in au if e['name_en'] == name]
    assert mel['duration_days'] == 2 and mel['is_tentative'] and mel['source_label'] == 'Nager.Date'
    assert mel['scope_note'] == '멜버른(빅토리아주) 한정' and [c['id'] for c in mel['cities']] == ['au-melbourne']
    assert syd['duration_days'] == 1 and [c['id'] for c in syd['cities']] == ['au-sydney']
    assert next(e for e in events if e['country_code'] == 'ES')['scope_note'] == '바르셀로나(카탈루냐) 한정'


def test_cache(api):
    r = api.get(API)
    assert r.headers['x-tripwiki-cache'] == 'MISS'
    assert r.headers['cache-control'] == 'public, max-age=60, s-maxage=600, stale-while-revalidate=3600'
    assert api.get(API).headers['x-tripwiki-cache'] == 'HIT'
    db.upsert_holidays('JP', [{'date': '2027-04-29', 'name': 'Shōwa Day'}], 'has_events')
    fresh = api.get(API)
    assert fresh.headers['x-tripwiki-cache'] == 'MISS' and fresh.json()['summary']['total_events'] == r.json()['summary']['total_events'] + 1


def test_document_and_discovery(api):
    data = api.get(API).json()
    r = api.get(PATH)
    assert r.status_code == api.head(PATH).status_code == 200
    html = r.text
    assert f'<link rel="canonical" href="{BASE}{PATH}">' in html
    assert '<title>해외여행 현지 주요 연휴 캘린더 | 24개국 춘절·뗏·송끄란·골든위크 총정리 — 트립위키</title>' in html
    assert '2027-02-05 ~ 2027-02-13 (9일)' in html and '<h3>2027-02</h3>' in html
    for c in data['countries']:
        if c['source']:
            assert f'href="{escape(c["source"]["url"])}"' in html
        if c['caveat']:
            assert escape(c['caveat']) in html
        for city in c['cities']:
            assert f'href="{city["city_url"]}"' in html
    graph = json.loads(re.search(r'<script id="trip-schema"[^>]*>(.*?)</script>', html)[1])['@graph']
    assert graph == data['page_meta']['schema']['@graph']
    assert [n['@type'] for n in graph] == ['WebPage', 'FAQPage', 'BreadcrumbList']
    assert len(data['faqs']) == 4
    assert graph[1]['mainEntity'] == [{'@type': 'Question', 'name': q['question'], 'acceptedAnswer': {
        '@type': 'Answer', 'text': q['answer']}} for q in data['faqs']]
    for q in data['faqs']:
        assert f'<dt>{escape(q["question"])}</dt><dd>{escape(q["answer"])}</dd>' in html
    for request in (api.get, api.head):
        redirect = request(PATH + '/', follow_redirects=False)
        assert (redirect.status_code, redirect.headers['location']) == (301, PATH)
    assert f'href="{PATH}"' in api.get('/').text
    assert f'<loc>{BASE}{PATH}</loc>' in api.get('/sitemap.xml').text
    assert f'({BASE}{PATH})' in api.get('/llms.txt').text

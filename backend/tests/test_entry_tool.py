"""Offline contract for the Korean-passport comparison document and API."""
import json
import re
import socket
from html import escape
from urllib.parse import urlsplit

import pytest

from app import main
from app.entry_rules import ENTRY
from app.seed_data import DESTINATIONS

PATH = '/tools/entry'
API = '/api' + PATH
BASE = 'https://example.test'
CATEGORIES = {
    'pre_auth_paid': set('US GB CA AU NZ ID'.split()),
    'arrival_card_required': set('TH TW VN SG PH MY GU'.split()),
    'visa_free_optional': set('JP CN FR IT ES CH CZ DE'.split()),
    'visa_free_simple': set('HK TR AE'.split()),
}


@pytest.fixture(autouse=True)
def environment(monkeypatch, tmp_path):
    def no_network(*args, **kwargs):
        pytest.fail('Entry tool must not open outbound connections')
    monkeypatch.setattr(socket.socket, 'connect', no_network)
    monkeypatch.setattr(main, 'STATIC_DIR', tmp_path / 'no-build')
    monkeypatch.setenv('PUBLIC_BASE_URL', BASE)


def test_groups_scope_and_order(api):
    data = api.get(API).json()
    assert data['scope']['passport'] == 'KR' and data['scope']['purpose'] == '단기 관광'
    assert data['summary'] == dict(total_countries=24, total_cities=39, verified_count=17,
                                   pre_auth_paid_count=6, arrival_card_required_count=7,
                                   visa_free_optional_count=8, visa_free_simple_count=3)
    items = data['items']
    assert len(items) == 24
    for category, codes in CATEGORIES.items():
        assert {i['country_code'] for i in items if i['category'] == category} == codes
    for i in items:
        cities = [d for d in DESTINATIONS if d['country_code'] == i['country_code']]
        assert i['popular'] == any(d['popular'] for d in cities)
        assert i['cities'] == [dict(id=d['id'], city_ko=d['city_name_ko'], city_url='/city/' + d['id']) for d in cities]
    order = [(not i['popular'], list(CATEGORIES).index(i['category']), i['country_ko']) for i in items]
    assert order == sorted(order)


def test_reviews_sources_and_timing(api):
    items = api.get(API).json()['items']
    assert {i['country_code'] for i in items if i['verified_at'] is None} == set('JP HK SG PH MY TR AE'.split())
    for i in items:
        code = i['country_code']
        dest = next(d for d in DESTINATIONS if d['country_code'] == code)
        rule = ENTRY.get(code, {})
        assert i['verified_at'] == rule.get('verified_at')
        assert i['summary'] == dest['visa_summary']
        assert i['official_sources'] == (rule.get('official_sources') or [dest['entry_link_url']])
        assert i['primary_link_url'] == i['official_sources'][0]
        assert i['primary_link_label'] == dest['entry_link_label']
        url = urlsplit(i['primary_link_url'])
        assert url.scheme == 'https' and url.hostname
        if code in {'TW', 'ID', 'TH', 'VN', 'MY', 'PH', 'SG'}:
            assert (i['timing_mode'], i['window_days']) == ('window_before_arrival', 7 if code == 'TW' else 3)
        elif i['category'] in ('pre_auth_paid', 'arrival_card_required'):
            assert (i['timing_mode'], i['window_days']) == ('pre_departure_recommended', 7)
        else:
            expected = 'none' if i['category'] == 'visa_free_simple' else 'optional_before_arrival'
            assert (i['timing_mode'], i['window_days']) == (expected, None)
        if i['category'] == 'arrival_card_required':
            assert i['scam_warning'] == (code != 'GU')


def test_response_cache(api):
    first = api.get(API)
    assert first.headers['x-tripwiki-cache'] == 'MISS'
    assert first.headers['cache-control'] == 'public, max-age=60, s-maxage=600, stale-while-revalidate=3600'
    again = api.get(API)
    assert again.headers['x-tripwiki-cache'] == 'HIT' and again.json() == first.json()


def test_no_js_document_and_schema(api):
    response = api.get(PATH)
    assert response.status_code == 200 and api.head(PATH).status_code == 200
    data = api.get(API).json()
    html = response.text
    assert '<title>한국 여권 무비자·전자입국신고서 비교 | 24개국 TDAC·TWAC·ESTA 총정리 — 트립위키</title>' in html
    assert f'<link rel="canonical" href="{BASE}{PATH}">' in html
    graph = json.loads(re.search(r'<script id="trip-schema"[^>]*>(.*?)</script>', html)[1])['@graph']
    assert graph == data['page_meta']['schema']['@graph']
    assert [g['@type'] for g in graph] == ['WebPage', 'FAQPage', 'BreadcrumbList']
    assert len(data['faqs']) == 4
    assert graph[1]['mainEntity'] == [{'@type': 'Question', 'name': q['question'], 'acceptedAnswer':
        {'@type': 'Answer', 'text': q['answer']}} for q in data['faqs']]
    for q in data['faqs']:
        assert f'<dt>{escape(q["question"])}</dt><dd>{escape(q["answer"])}</dd>' in html
    body = html.split('<tbody>')[1].split('</tbody>')[0]
    rows = re.findall(r'<tr>(.*?)</tr>', body, re.S)
    assert len(rows) == 24
    for row, i in zip(rows, data['items']):
        assert f'href="{escape(i["primary_link_url"])}" rel="noopener noreferrer"' in row
        assert escape(i['summary']) in row
        assert (f'<time datetime="{i["verified_at"]}">' if i['verified_at'] else '검수일 미기록') in row
        assert re.findall(r'href="(/city/[^\"]+)"', row) == [c['city_url'] for c in i['cities']]


def test_redirect_and_discovery(api):
    for request in (api.get, api.head):
        r = request(PATH + '/', follow_redirects=False)
        assert (r.status_code, r.headers['location']) == (301, PATH)
    assert f'href="{PATH}"' in api.get('/').text
    assert f'<loc>{BASE}{PATH}</loc>' in api.get('/sitemap.xml').text
    assert f'({BASE}{PATH})' in api.get('/llms.txt').text

"""Voltage hub: one origin-specific judgment shared by API and server HTML."""
import json
import re
import socket
from collections import Counter
from html import escape
from pathlib import Path

import pytest

from app import main
from app.reliability import power_view
from app.seed_data import DESTINATIONS, ORIGIN_COUNTRIES, ORIGIN_MAP

PATH = '/tools/voltage'
API = '/api' + PATH
BASE = 'https://example.test'
CONFIG = Path(__file__).resolve().parents[2] / 'config/affiliates.json'


@pytest.fixture(autouse=True)
def environment(monkeypatch, tmp_path):
    def no_network(*args, **kwargs):
        pytest.fail('Voltage lookup must not open an outbound connection')

    monkeypatch.setattr(socket.socket, 'connect', no_network)
    monkeypatch.setattr(main, 'CONFIG_PATH', CONFIG)
    monkeypatch.setattr(main, 'STATIC_DIR', tmp_path / 'no-build')
    monkeypatch.setenv('PUBLIC_BASE_URL', BASE)


@pytest.mark.parametrize('query,code,country', [('', 'KR', 'KR'), ('?from=JP', 'JP', 'JP'),
                                               ('?from=US-E', 'US', 'US'), ('?from=US-W', 'US-W', 'US')])
def test_power_by_origin(api, query, code, country):
    result = api.get(API + query).json()
    assert [o['code'] for o in result['origins']] == [o['code'] for o in ORIGIN_COUNTRIES]
    assert result['origin'] == next(o for o in result['origins'] if o['code'] == code)
    assert result['origin']['country_code'] == country
    dests = {d['id']: d for d in DESTINATIONS if d['country_code'] != country}
    items = result['items']
    assert len(items) == len(dests) and {i['dest_id'] for i in items} == dests.keys()
    priority = ['adapter_needed', 'partial', 'compatible']
    order = []
    pins = Counter()
    mismatch = 0
    for i in items:
        dest = dests[i['dest_id']]
        expected = power_view(ORIGIN_MAP[code], dest)
        assert {k: i[k] for k in expected} == expected
        assert i['plug_compatible'] == (expected['pin_fit'] == 'compatible')
        assert i['voltage'] == f"{i['voltage_num']}V / {i['frequency_hz']}Hz" == dest['voltage']
        assert i['city_url'] == '/city/' + dest['id']
        order.append((not i['popular'], priority.index(i['pin_fit']), i['country_ko'], i['city_ko']))
        pins[expected['pin_fit']] += 1
        mismatch += expected['electrical_fit'] == 'voltage_mismatch'
    assert order == sorted(order)
    assert result['summary'] == {
        'total_cities': len(dests), 'total_countries': len({d['country_code'] for d in dests.values()}),
        **{p + '_count': pins[p] for p in priority}, 'voltage_mismatch_count': mismatch,
    }
    if code == 'KR':
        assert result['origin'] == dict(code='KR', country_code='KR', country_name_ko='대한민국',
                                        flag='🇰🇷', voltage=220, frequency=60, plug_types=['C', 'F'])
        assert result['summary'] == dict(total_cities=39, total_countries=24, adapter_needed_count=20,
                                         partial_count=15, compatible_count=4, voltage_mismatch_count=11)


def test_cache_keys_and_fallback(api):
    first = api.get(API)
    assert first.headers['x-tripwiki-cache'] == 'MISS'
    assert first.headers['cache-control'] == 'public, max-age=60, s-maxage=600, stale-while-revalidate=3600'
    for code in ('KR', 'unknown'):
        again = api.get(API, params={'from': code})
        assert again.headers['x-tripwiki-cache'] == 'HIT' and again.json() == first.json()
    assert api.get(API + '?from=US-E').headers['x-tripwiki-cache'] == 'MISS'
    assert api.get(API + '?from=US').headers['x-tripwiki-cache'] == 'HIT'


def test_no_js_document_matches_payload(api):
    response = api.get(PATH)
    assert response.status_code == 200 and api.head(PATH).status_code == 200
    html = response.text
    data = api.get(API).json()
    assert '<title>국가별 전압·돼지코 어댑터 판정기 | 24개국 39개 도시 플러그 총정리 — 트립위키</title>' in html
    assert '24개국 39개 도시 전압·플러그 판정표' in html
    assert re.findall(r'href="(/city/[^\"]+)"', html) == [i['city_url'] for i in data['items']]
    graph = json.loads(re.search(r'<script id="trip-schema"[^>]*>(.*?)</script>', html)[1])['@graph']
    assert graph == data['page_meta']['schema']['@graph']
    assert [node['@type'] for node in graph] == ['WebPage', 'FAQPage', 'BreadcrumbList']
    assert len(data['faqs']) == 4
    assert graph[1]['mainEntity'] == [{'@type': 'Question', 'name': q['question'],
        'acceptedAnswer': {'@type': 'Answer', 'text': q['answer']}} for q in data['faqs']]
    for q in data['faqs']:
        assert f'<dt>{escape(q["question"])}</dt><dd>{escape(q["answer"])}</dd>' in html
    adapter = data['adapter_item']
    assert adapter['id'] == 'multi-adapter' and set(adapter) == {'id', 'name', 'reason', 'tag_label', 'price_hint', 'url'}
    disclosure = escape(data['coupang_disclosure'])
    assert disclosure and html.index(disclosure) < html.index(f'href="{escape(adapter["url"])}" rel="sponsored noopener noreferrer"')


@pytest.mark.parametrize('bad_item', [None, {'id': 'multi-adapter', 'url': 'http://example.test'},
                                      {'id': 'other', 'url': 'https://example.test'}])
def test_no_eligible_affiliate(api, monkeypatch, bad_item):
    monkeypatch.setattr(main, 'load_affiliates_config', lambda: {'gear_items': [bad_item] if bad_item else []})
    assert api.get(API).json()['adapter_item'] is None
    assert 'rel="sponsored noopener noreferrer"' not in api.get(PATH).text


def test_canonical_redirect_and_discovery(api):
    for request in (api.get, api.head):
        for query in ('', '?from=JP'):
            response = request(PATH + '/' + query, follow_redirects=False)
            assert (response.status_code, response.headers['location']) == (301, PATH + query)
    html = api.get(PATH + '?from=JP').text
    assert '일본 출발 · 24개국 35개 도시' in html and 'href="/city/jp-tokyo"' not in html
    assert f'<link rel="canonical" href="{BASE}{PATH}">' in html
    assert 'href="/tools/voltage"' in api.get('/').text
    assert f'<loc>{BASE}{PATH}</loc>' in api.get('/sitemap.xml').text
    assert f'({BASE}{PATH})' in api.get('/llms.txt').text

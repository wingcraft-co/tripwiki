"""Dated, passport-specific editorial facts; never infer nationality from origin."""

REVIEW_DATE = '2026-11-27'


def mofa_page(number):
    return f'https://www.0404.go.kr/ntnSafetyInfo/{number}/detail'


RECHECK_DATE = '2026-11-30'
MONTHLY_CHECK_DATE = '2026-12-01'
JAN_2027_CHECK_DATE = '2027-01-01'


def rule(summary, label, url, *evidence, verified_at=REVIEW_DATE):
    return dict(summary=summary, passport='KR', purpose='단기 관광',
                verified_at=verified_at, official_sources=[url, *evidence], link_label=label)


ESTA_FEES = 'https://www.federalregister.gov/d/2026-20185'
SCHENGEN = rule('솅겐 단기 관광은 180일 중 최대 90일. 대상 여행자는 외부 국경에서 EES 출입국 및 생체정보 등록. ETIAS는 검수일 현재 미시행으로 신청하거나 결제하지 않습니다.',
                'EU EES 안내', 'https://travel-europe.europa.eu/ees_en', 'https://travel-europe.europa.eu/etias_en',
                verified_at=JAN_2027_CHECK_DATE)
ENTRY = {
    'TW': rule('단기 관광 최대 90일. 종이 입국신고서 대신 온라인 TWAC 필수. 무료이며 도착일 포함 7일 이내 공식 사이트에서 제출합니다.',
               'TWAC 무료 신고', 'https://twac.immigration.gov.tw', mofa_page(372),
               verified_at=JAN_2027_CHECK_DATE),
    'ID': rule('한국 일반여권 단기 관광: 도착비자 또는 e-VOA(30일, IDR 500,000). 별도로 무료 All Indonesia 통합 신고(세관, 검역 등)와 발리 관광세 IDR 150,000(면제 대상 제외)를 확인하세요.',
               'All Indonesia 통합 신고', 'https://allindonesia.imigrasi.go.id/', 'https://evisa.imigrasi.go.id/', 'https://lovebali.baliprov.go.id/', mofa_page(181),
               verified_at=JAN_2027_CHECK_DATE),
    'TH': rule('한국 일반여권 단기 관광은 최대 90일 무비자. 입국 시 종이 신고 대신 TDAC 필수. 도착일 포함 3일 이내(금요일 도착: 수~금) 무료 제출. 입국심사 없는 환승 등은 제외되며 유료 대행 사칭에 주의하세요.',
               'TDAC 무료 신고', 'https://tdac.immigration.go.th/', mofa_page(260),
               verified_at=JAN_2027_CHECK_DATE),
    'MY': rule('한국 일반여권 단기 관광은 최대 90일 무비자. 도착일 포함 3일 이내 무료 MDAC 등록 필수. 2027-01-01부터 새로운 MDAC 등록 방식이 단계적 시행되어 여행정보와 건강신고(Health Declaration)를 함께 제출하며, 전자여권은 MyNIISe 2.0 앱 또는 말레이시아 이민국 NIISe 포털에서 등록합니다. 비공식 유료 대행 사이트에 주의하세요.',
               '말레이시아 MDAC 공식', 'https://imigresen-online.imi.gov.my/mdac/main',
               'https://www.imi.gov.my/',
               'https://www.0404.go.kr/bbs/safetyNtc/13155/detail2?ntnCd=56',
               mofa_page(56),
               verified_at=JAN_2027_CHECK_DATE),
    'CN': rule('한국 일반여권 단기 관광은 중국 외교부와 주한중국대사관 공지(2026-12-01) 기준 2028-12-31까지 최대 30일 무비자. 2027-01-04부터 무사증 입국 사전신고제(C-ETA, consular.mfa.gov.cn/CETA)가 시행되며 2027-03-31까지 3개월 유예기간이 적용됩니다(유예기간 종료 후 미신고 또는 미승인 시 사전 사증 필요). 전자 입국신고서는 중국 이민관리국에서 작성하며, 이용이 어려우면 입국장 작성 방법을 확인하세요.',
               '중국 이민관리국 입국신고', 'https://s.nia.gov.cn/ArrivalCardFillingPC/',
               'https://www.mfa.gov.cn/wjbzwfwpt/kzx/tzgg/202612/t20261201_12070696.html',
               'https://kr.china-embassy.gov.cn/yhjl/202612/t20261201_12070827.htm',
               'https://www.0404.go.kr/bbs/safetyNtc/2347937/detail2?ntnCd=189',
               mofa_page(189),
               'https://www.singaporeair.com/en_UK/sg/travel-info/baggage/baggage-restrictions/',
               verified_at=JAN_2027_CHECK_DATE),
    'VN': rule('한국 일반여권 단기 관광은 최대 45일 무비자(여권 잔여 유효기간 6개월 이상). 입국 전 도착 72시간 이내 베트남 이민국 공식 포털에서 사전입국신고(PAI)를 무료로 제출하세요. 다낭공항은 2026-10-20부터 외국인 전원 의무이며, 다른 국제공항도 출발 전 적용 여부를 확인하세요. 미신고 시 현장 신고는 가능하지만 입국심사가 지연될 수 있고, 유사 사이트에 개인정보를 입력하지 마세요.',
               '베트남 사전입국신고(PAI)', 'https://prearrival.immigration.gov.vn/',
               'https://overseas.mofa.go.kr/vn-danang-ko/brd/m_22965/view.do?seq=328', 'https://evisa.gov.vn/',
               verified_at=RECHECK_DATE),
    'US': rule('비자면제프로그램 요건을 충족하는 전자여권 여행자는 ESTA 사전 승인 후 최대 90일. 2026-10-16부터 승인 USD 40.62(거절 시 처리비 USD 10.62). 방문비자로 여행하면 별도 ESTA 불필요.',
               'CBP ESTA 신청', 'https://esta.cbp.dhs.gov/', ESTA_FEES,
               verified_at=JAN_2027_CHECK_DATE),
    'GU': rule('괌과 북마리아나에만 관광하는 적격자는 최대 45일 G-CNMI ETA(무료) 또는 유효한 ESTA로 입국. 유효한 방문비자 또는 ESTA 보유자는 G-CNMI ETA 중복 신청 불필요. 미국 본토 여행에는 괌 전용 허가를 사용할 수 없습니다.',
               'CBP G-CNMI ETA', 'https://g-cnmi-eta.cbp.dhs.gov/', mofa_page(69), 'https://www.federalregister.gov/d/2024-00645'),
    'GB': rule('단기 관광 ETA GBP 20. 입국심사를 거치는 환승에도 필요하지만 입국심사 없는 airside 환승은 제외. 유효한 영국 비자나 체류 허가 보유자는 별도 ETA 불필요.',
               '영국 정부 ETA', 'https://www.gov.uk/eta',
               verified_at=JAN_2027_CHECK_DATE),
    'NZ': rule('비자면제 단기 관광 NZeTA: 공식 앱 NZD 17 / 웹 NZD 23 + 방문객 IVL NZD 100(합계 117 / 123). 입국 없는 적격 환승은 IVL 면제. 비자, 거주 자격 등 예외는 이민국 확인.',
               '뉴질랜드 이민국 NZeTA', 'https://www.immigration.govt.nz/visas/new-zealand-electronic-travel-authority-nzeta/', mofa_page(25)),
    'AU': rule('한국 일반여권 단기 관광 ETA(601): 공식 Australian ETA 앱 서비스 요금 AUD 20, 별도 비자 신청료 없음. 이미 유효한 방문 비자가 있으면 ETA를 중복 신청하지 않습니다.',
               '호주 내무부 ETA', 'https://immi.homeaffairs.gov.au/visas/getting-a-visa/visa-listing/electronic-travel-authority-601',
               verified_at=MONTHLY_CHECK_DATE),
    'CA': rule('비자면제 일반여권의 항공 입국 및 항공 환승 eTA는 CAD 7. 육로/해로 입국 또는 유효한 캐나다 방문비자 소지자는 별도 eTA 불필요.',
               '캐나다 이민부 eTA', 'https://www.canada.ca/en/immigration-refugees-citizenship/services/visit-canada/eta.html', mofa_page(204),
               verified_at=JAN_2027_CHECK_DATE),
    **dict.fromkeys(('FR', 'IT', 'ES', 'CH', 'CZ', 'DE'), SCHENGEN),
}

SAFETY_REVIEWS = {
    # country_level: a country-wide level confirmed at review time, shown dated when the live feed is off.
    'AE': dict(summary='검수 당시 UAE 전 지역 3단계(출국권고). 주두바이총영사관도 단기체류자에게 긴급한 용무가 아니면 출국을 권고하고 있습니다. 출발 전 현행 경보를 다시 확인하세요.', verified_at=JAN_2027_CHECK_DATE,
               country_level=3,
               official_sources=[mofa_page(135), 'https://overseas.mofa.go.kr/ae-dubai-ko/index.do']),
    'MY': dict(summary='사바 동부 도서 및 동부 해안 일부는 3단계(출국권고). 코타키나발루 시내 전체에 적용되는 단계가 아닙니다. 이동 지역의 지도 경계를 확인하세요.', verified_at=JAN_2027_CHECK_DATE, official_sources=[mofa_page(56)]),
}


# Display groups for the KR short-tourism comparison, not new reviews. Never
# borrow a review date from a safety advisory or the site's collection clock.
ENTRY_CATEGORIES = {
    'pre_auth_paid': '유료 사전승인·비자',
    'arrival_card_required': '무료 전자신고 필수',
    'visa_free_optional': '무비자·권장/현장등록',
    'visa_free_simple': '단순 무비자',
}

ENTRY_CATEGORIES_EN = {
    'pre_auth_paid': 'Paid pre-auth / visa',
    'arrival_card_required': 'Free e-arrival required',
    'visa_free_optional': 'Visa-free / optional registration',
    'visa_free_simple': 'Simple visa-free',
}


def _comparison(category, stay, system, fee, mode, days, timing, scam=False):
    return dict(category=category, category_label=ENTRY_CATEGORIES[category], stay_label=stay,
                system_name=system, fee_label=fee, timing_mode=mode, window_days=days,
                timing_label=timing, scam_warning=scam)


def _pre_auth(stay, system, fee, category='pre_auth_paid'):
    return _comparison(category, stay, system, fee, 'pre_departure_recommended', 7,
                       '출발 7일 전부터 준비 권장 (의무 기한 아님)')


def _arrival(stay, system, days, timing):
    return _comparison('arrival_card_required', stay, system, '무료 (유료 대행 주의)',
                       'window_before_arrival', days, timing, scam=True)


ENTRY_COMPARISONS = {
    'US': _pre_auth('적격자 최대 90일', 'ESTA', '승인 USD 40.62 (거절 시 USD 10.62)'),
    'GB': _pre_auth('단기 관광', '영국 ETA', 'GBP 20'),
    'CA': _pre_auth('비자면제 단기 관광', '캐나다 eTA (항공 입국·환승)', 'CAD 7'),
    'AU': _pre_auth('단기 관광', '호주 ETA 601', '공식 앱 서비스 요금 AUD 20'),
    'NZ': _pre_auth('비자면제 단기 관광', 'NZeTA + IVL', '앱 NZD 117 / 웹 NZD 123 (IVL 포함)'),
    'ID': _comparison('pre_auth_paid', '도착비자 30일', '도착비자/e-VOA + All Indonesia',
                      '비자 IDR 500,000 · 통합 신고 무료', 'window_before_arrival', 3,
                      'All Indonesia 신고는 도착일 포함 3일 이내 (비자와 별도)'),
    'TH': _arrival('무비자 최대 90일', 'TDAC 전자입국신고서', 3, '도착일 포함 3일 이내 무료 제출'),
    'TW': _arrival('단기 관광 최대 90일', 'TWAC 전자입국신고서', 7, '도착일 포함 7일 이내 제출'),
    'VN': _arrival('무비자 최대 45일', 'PAI 사전입국신고', 3, '도착 전 72시간 이내 (다낭 필수, 다른 공항 적용 여부 확인)'),
    'SG': _arrival('무비자 90일', 'SG Arrival Card', 3, '도착일 포함 3일 이내 제출'),
    'PH': _arrival('무비자 30일', 'eTravel', 3, '도착 전 72시간 이내 등록'),
    'MY': _arrival('무비자 90일', 'MDAC (여행정보·건강신고)', 3, '도착일 포함 3일 이내 제출 (2027-01-01부터 건강신고 추가·MyNIISe 2.0/NIISe 포털 단계적 시행)'),
    'GU': _pre_auth('괌·북마리아나 적격자 최대 45일', 'G-CNMI ETA 또는 유효한 ESTA',
                    'G-CNMI ETA 무료 (ESTA는 별도 유료)', category='arrival_card_required'),
    'JP': _comparison('visa_free_optional', '무비자 90일', 'Visit Japan Web', '사전 등록 무료',
                      'optional_before_arrival', None, '출발 전 등록 권장'),
    'CN': _comparison('visa_free_optional', '2028-12-31까지 최대 30일 무비자', 'C-ETA 사전신고 · 전자 입국신고',
                      '무비자 (사전신고 확인)', 'optional_before_arrival', None, '2027-01-04 C-ETA 시행 (2027-03-31까지 유예) · 전자 입국신고 확인'),
    **dict.fromkeys(('FR', 'IT', 'ES', 'CH', 'CZ', 'DE'), _comparison(
        'visa_free_optional', '솅겐 180일 중 최대 90일', 'EES 외부 국경 등록', 'ETIAS 미시행 (결제 불필요)',
        'optional_before_arrival', None, '대상자는 외부 국경에서 EES 등록', scam=True)),
    **dict.fromkeys(('HK', 'TR', 'AE'), _comparison('visa_free_simple', '무비자 90일', '단순 무비자',
                                                   '비자 수수료 없음', 'none', None, '출발 전 공식 안내 확인')),
}

ENTRY_FAQS = [
    {'question': '태국 TDAC·대만 TWAC·베트남 PAI 같은 전자입국신고서는 유료인가요?',
     'answer': '아닙니다. 공식 정부 사이트에서 무료로 제출합니다. 검색 광고나 대행 사이트에서 결제 화면이 나오면 공식 도메인인지 다시 확인하세요.'},
    {'question': '유럽(솅겐) 여행 시 ETIAS를 지금 신청해야 하나요?',
     'answer': '아닙니다. ETIAS는 아직 시행되지 않아 사전 신청이나 결제가 필요하지 않습니다. 현재는 대상자 외부 국경 EES 등록 안내와 여권 유효기간 기준을 확인하면 됩니다.'},
    {'question': '미국 ESTA·영국 ETA·호주 ETA·캐나다 eTA는 출발 며칠 전에 신청해야 하나요?',
     'answer': '정해진 의무 기한은 없지만 심사나 추가 확인에 시간이 걸릴 수 있습니다. 출발 전 최소 7일 이상 여유를 두고 공식 사이트나 공식 앱에서 신청하는 편이 안전합니다.'},
    {'question': '괌 여행은 미국 ESTA가 꼭 필요한가요?',
     'answer': '괌과 북마리아나 제도만 단기 관광하는 적격자는 무료 G-CNMI ETA로 입국할 수 있습니다. 이미 유효한 ESTA나 미국 방문비자가 있다면 G-CNMI ETA를 중복 신청하지 않아도 됩니다.'},
]

ENTRY_FAQS_EN = [
    {'question': 'Are digital arrival cards like Thailand TDAC, Taiwan TWAC, or SG Arrival Card paid?',
     'answer': 'No. Official government arrival cards are free. Always double-check the government domain if a search result asks for payment.'},
    {'question': 'Does this table cover every passport nationality?',
     'answer': 'The curated comparison is verified for South Korean ordinary passports (short tourism). For other passports, use the official destination portal links directly.'},
    {'question': 'When should I apply for paid pre-authorizations like US ESTA or UK ETA?',
     'answer': 'Apply through the official government portal or app well before departure (at least 7 days is recommended) in case manual review takes longer.'},
]

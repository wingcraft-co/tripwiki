import { useEffect, useRef, useState } from "react";
import type { VoltageToolItem, VoltageToolResponse } from "../types";
import { trackEvent } from "../utils/analytics";
import { applyPageMeta, cityHref, type FollowLink } from "../utils/routes";
import { CountryFlag } from "./CountryFlag";

const pinLabels = { adapter_needed: "어댑터 필수", partial: "일부 호환 · 어댑터 권장", compatible: "어댑터 불필요" } as const;
const fits = { all: "전체", adapter_needed: "어댑터 필수", partial: "일부 호환·권장", compatible: "어댑터 불필요", voltage_mismatch: "전압 다름 주의" } as const;
const regions = ["전체", "동아시아", "동남아시아", "유럽", "미주", "대양주", "중동"];
const devices = { charger: "스마트폰·노트북 충전기", heat: "고데기·드라이기(고열 기기)", strip: "한국 멀티탭" } as const;
type Device = keyof typeof devices;

function CheckResult({ data, city, checked, onFollowLink }: {
  data: VoltageToolResponse; city: VoltageToolItem; checked: Device[]; onFollowLink: FollowLink;
}) {
  const adapter = data.adapter_item;
  const mismatch = city.electrical_fit === "voltage_mismatch";
  const lowVoltage = city.voltage_num !== null && city.voltage_num >= 100 && city.voltage_num <= 120;
  return <div className="tb-voltage-result">
    <div aria-live="polite" aria-atomic="true">
      <div className="tb-v-location"><CountryFlag code={city.country_code} /> {city.country_ko} · {city.city_ko}</div>
      <h3 className="tb-v-verdict" data-fit={city.pin_fit}>{pinLabels[city.pin_fit]}</h3>
      <p className="tb-v-spec"><strong>{city.voltage_num ? `${city.voltage_num}V` : city.voltage || "전압 미확인"}</strong><span>{city.frequency_hz ? `${city.frequency_hz}Hz` : "주파수 현지 확인"}</span></p>
      <div className="tb-v-plugs" aria-label="현지 플러그 타입">{city.plug_types.map(p => <span key={p}>{p} 타입</span>)}</div>
      <p>{city.plug_note}</p>
      <p className="tb-v-caution">{mismatch ? "출발국과 전압이 다릅니다. " : city.electrical_fit === "check_label" ? "입력 전압 확인이 필요합니다. " : ""}어댑터는 핀 모양만 바꾸며 전압이나 주파수를 바꾸지 않습니다.</p>
      <ul className="tb-v-advice">
        {checked.includes("charger") && <li><strong>충전기</strong> 라벨의 INPUT이 100~240V이고 현지 주파수를 지원하는지 확인하세요. 두 조건을 만족하면 핀 모양만 맞추면 됩니다.</li>}
        {checked.includes("heat") && <li>{(mismatch || lowVoltage) && <b className="tb-v-warning">어댑터만으로는 해결 불가</b>}<strong>고열 기기</strong> 220V 전용이라면 현지 전압·주파수와 정격이 일치할 때만 사용하세요. 다르면 현지 대여나 프리볼트 제품을 우선하고, 변압기는 제조사가 허용한 용량·사용 조건을 확인하세요.</li>}
        {checked.includes("strip") && <li><strong>한국 멀티탭</strong> 어댑터 1개에 연결해도 전압은 그대로입니다. 한국 플러그와의 접지 호환, 멀티탭·어댑터 각각의 정격과 기기 합산 전력을 확인하고 고열 기기를 함께 꽂지 마세요.</li>}
      </ul>
    </div>
    <a className="tb-link" href={cityHref(city.dest_id)} onClick={onFollowLink}>도시 브리핑 보기 →</a>
    {city.pin_fit !== "compatible" && adapter && /^https:\/\//i.test(adapter.url) && data.coupang_disclosure && <aside className="tb-v-product">
      <p data-disclosure>{data.coupang_disclosure}</p><strong>{adapter.name}</strong><p>{adapter.reason}</p>
      <a className="tb-link" href={adapter.url} target="_blank" rel="sponsored noopener noreferrer" onClick={() => trackEvent("voltage_tool_affiliate_click", { origin: data.origin.code, city: city.dest_id, item_id: adapter.id })}>멀티어댑터 확인 ↗</a>
    </aside>}
  </div>;
}

function CityIndex({ items, onSelect, onFollowLink }: { items: VoltageToolItem[]; onSelect: (id: string) => void; onFollowLink: FollowLink }) {
  const [search, setSearch] = useState("");
  const [fit, setFit] = useState<keyof typeof fits>("all");
  const [region, setRegion] = useState("전체");
  const term = search.trim().toLowerCase();
  const plug = /^(?:type\s*)?([a-o])(?:\s*타입)?$/i.exec(term)?.[1]?.toUpperCase();
  const found = items.filter(c => (region === "전체" || region === c.region) &&
    (fit === "all" || fit === c.pin_fit || fit === c.electrical_fit) && (plug ? c.plug_types.includes(plug) :
      [c.country_ko, c.city_ko, c.city_en, c.country_code].some(text => text.toLowerCase().includes(term))));
  return <section className="tb-v-index"><h2 className="tb-sub">{items.length}개 도시 전체 비교</h2>
    <label className="tb-v-search">국가·도시·플러그 타입 검색<input className="tb-input" type="search" placeholder="예: 일본, 도쿄, G 타입" value={search} onChange={e => setSearch(e.target.value)} /></label>
    <fieldset className="tb-v-filters"><legend>핀·전압 판정</legend>{(Object.keys(fits) as (keyof typeof fits)[]).map(key => <button type="button" key={key} aria-pressed={fit === key} onClick={() => setFit(key)}>{fits[key]}</button>)}</fieldset>
    <fieldset className="tb-v-filters"><legend>권역</legend>{regions.map(r => <button type="button" key={r} aria-pressed={r === region} onClick={() => setRegion(r)}>{r}</button>)}</fieldset>
    <p className="tb-label tb-v-count" role="status">{found.length ? `검색 결과 ${found.length}곳 · 도시를 선택하면 위에서 판정을 확인할 수 있습니다.` : "조건에 맞는 도시가 없습니다."}</p>
    <ul className="tb-v-list">{found.map(c => <li key={c.dest_id}>
      <button type="button" onClick={() => onSelect(c.dest_id)} aria-label={`${c.city_ko} 즉시 판정`}><span><CountryFlag code={c.country_code} /><strong>{c.city_ko}</strong> {c.country_ko}</span>
        <span>{c.voltage} · {c.plug_types.join("/")} 타입</span><span className="tb-v-pin" data-fit={c.pin_fit}>{pinLabels[c.pin_fit]}</span></button>
      <a className="tb-link" href={cityHref(c.dest_id)} onClick={onFollowLink} aria-label={`${c.city_ko} 도시 브리핑`}>도시 브리핑</a>
    </li>)}</ul>
  </section>;
}

export function VoltageToolPage({ originCode, onOrigin, onFollowLink }: { originCode: string; onOrigin: (code: string) => void; onFollowLink: FollowLink }) {
  const [snapshot, setSnapshot] = useState<{ key: string; data: VoltageToolResponse } | null>(null);
  const [errorKey, setErrorKey] = useState<string | null>(null);
  const [attempt, setAttempt] = useState(0);
  const [cityId, setCityId] = useState("jp-tokyo");
  const [checked, setChecked] = useState<Device[]>(["charger"]);
  const destination = useRef<HTMLSelectElement>(null);
  const data = snapshot?.key === originCode ? snapshot.data : null;
  const city = data?.items.find(c => c.dest_id === cityId) || data?.items[0];
  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      try {
        const response = await fetch(`/api/tools/voltage?${new URLSearchParams({ from: originCode })}`, { signal: controller.signal });
        if (!response.ok) throw new Error("voltage unavailable");
        const result: VoltageToolResponse = await response.json();
        if (controller.signal.aborted) return;
        applyPageMeta(result.page_meta);
        setSnapshot({ key: originCode, data: result });
      } catch {
        if (!controller.signal.aborted) setErrorKey(originCode);
      }
    }
    setErrorKey(null);
    void load();
    return () => controller.abort();
  }, [originCode, attempt]);

  return <main id="tb-main" className="tb-wrap tb-voltage"><header><p className="tb-kicker">여행 준비 도구</p>
    <h1 tabIndex={-1} className="tb-title">국가별 전압 · 돼지코 어댑터 판정기</h1>
    <p className="tb-intro">출발국 기준 {data?.summary.total_countries ?? 24}개국 {data?.summary.total_cities ?? 39}개 도시 플러그 호환·전압 즉시 비교</p></header>
    {data && <div className="tb-v-kpis">{[["어댑터 필수", data.summary.adapter_needed_count], ["일부 호환·권장", data.summary.partial_count], ["어댑터 불필요", data.summary.compatible_count], ["100~120V 주의", data.items.filter(c => c.voltage_num !== null && c.voltage_num >= 100 && c.voltage_num <= 120).length]].map(([label, n]) => <span key={label}>{label} <strong>{n}곳</strong></span>)}</div>}
    <section className="tb-v-check" aria-labelledby="tb-v-check-title"><div><h2 id="tb-v-check-title" className="tb-sub">내 기기 즉시 판정</h2>
      {snapshot && <label className="tb-v-field">출발국<select aria-label="출발국" className="tb-field" value={data?.origin.code ?? originCode} onChange={e => onOrigin(e.target.value)}>{snapshot.data.origins.map(o => <option key={o.code} value={o.code}>{o.country_name_ko} · {o.voltage}V</option>)}</select></label>}
      {city && data && <><label className="tb-v-field">여행지<select aria-label="여행지" className="tb-field" ref={destination} value={city.dest_id} onChange={e => setCityId(e.target.value)}>{data.items.map(c => <option key={c.dest_id} value={c.dest_id}>{c.city_ko} · {c.country_ko}</option>)}</select></label>
        <fieldset className="tb-v-devices"><legend>가져갈 기기 <small>여러 개 선택 가능</small></legend>{(Object.keys(devices) as Device[]).map(key => <label key={key}><input type="checkbox" checked={checked.includes(key)} onChange={e => setChecked(e.target.checked ? [...checked, key] : checked.filter(d => d !== key))} />{devices[key]}</label>)}</fieldset></>}
    </div>
    {data ? city ? <CheckResult data={data} city={city} checked={checked} onFollowLink={onFollowLink} /> : <p>이 출발국에는 비교할 도시가 없습니다.</p> : errorKey === originCode ? <div role="alert"><p>전압 정보를 불러오지 못했습니다.</p><button className="tb-action" type="button" onClick={() => setAttempt(n => n + 1)}>다시 시도</button></div> : <div className="tb-v-loading" role="status"><p>출발국 기준 전압 정보를 불러오는 중입니다.</p><span className="tb-skel-bar tb-skel-h1" aria-hidden="true" /></div>}
    </section>
    {data && <><CityIndex items={data.items} onSelect={id => {setCityId(id); destination.current?.focus({ preventScroll: true }); destination.current?.scrollIntoView({ block: "center" });}} onFollowLink={onFollowLink} />
      <section className="tb-v-faq"><h2 className="tb-sub">자주 묻는 질문</h2><div className="tb-faq-list">{data.faqs.map(f => <details key={f.question} className="tb-faq-item"><summary>{f.question}</summary><p>{f.answer}</p></details>)}</div></section></>}
  </main>;
}

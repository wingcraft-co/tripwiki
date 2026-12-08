import { useEffect, useRef, useState } from "react";
import type { EntryCategory, EntryToolItem, EntryToolResponse } from "../types";
import { trackEvent } from "../utils/analytics";
import { defaultArrival, entrySchedule } from "../utils/entryTiming";
import { applyPageMeta, cityHref, type FollowLink } from "../utils/routes";
import { CountryFlag } from "./CountryFlag";

const categories: Record<EntryCategory, string> = { pre_auth_paid: "유료 사전승인·비자", arrival_card_required: "무료 전자신고 필수", visa_free_optional: "무비자·권장/EES", visa_free_simple: "단순 무비자" };
const categoryKeys = Object.keys(categories) as EntryCategory[];
const regions = ["전체", "동아시아", "동남아시아", "유럽", "미주", "대양주", "중동"];
const quick = ["TH", "TW", "VN", "JP", "US", "GB", "CN", "FR"];
const normalize = (s: string) => s.toLowerCase().replace(/\s/g, "");
type PageProps = { passport: string; onPassport: (code: string) => void; onFollowLink: FollowLink };

function Official({ item, prominent = false }: { item: EntryToolItem; prominent?: boolean }) {
  if (!/^https:\/\//i.test(item.primary_link_url)) return null;
  return <a className={prominent ? "tb-action" : "tb-link"} href={item.primary_link_url} target="_blank" rel="noopener noreferrer"
    onClick={() => trackEvent("entry_tool_official_click", { country: item.country_code, location: prominent ? "calculator" : "list" })}>
    {prominent ? item.primary_link_label || "공식 정부 사이트" : "공식 사이트"} ↗</a>;
}
function Cities({ item, onFollowLink }: { item: EntryToolItem; onFollowLink: FollowLink }) {
  return <div className="et-cities" aria-label={`${item.country_ko} 도시 브리핑`}>{item.cities.map(c => <a key={c.id} href={cityHref(c.id)} onClick={onFollowLink} aria-label={`${c.city_ko} 도시 브리핑`}>{c.city_ko} →</a>)}</div>;
}
function CountryIndex({ data, onSelect, onFollowLink }: { data: EntryToolResponse; onSelect: (c: string) => void; onFollowLink: FollowLink }) {
  const [category, setCategory] = useState<EntryCategory | "all">("all");
  const [region, setRegion] = useState("전체");
  const [search, setSearch] = useState("");
  const term = normalize(search);
  const results = data.items.filter(i => (category === "all" || i.category === category) && (region === "전체" || i.region === region) &&
    [i.country_ko, i.country_en, i.system_name, i.country_code === "JP" ? "비짓재팬" : "", ...i.cities.map(c => c.city_ko)].some(s => normalize(s).includes(term)));
  return <section className="et-index"><h2 className="tb-sub">{data.summary.total_countries}개국 전체 비교</h2>
    <label className="et-field et-search">국가·도시·제도명 검색<input type="search" className="tb-input" placeholder="예: TDAC, ESTA, 비짓재팬, 다낭" value={search} onChange={e => setSearch(e.target.value)} /></label>
    <fieldset className="et-pills"><legend>입국 유형</legend><button type="button" aria-pressed={category === "all"} onClick={() => setCategory("all")}>전체 {data.summary.total_countries}</button>{categoryKeys.map(k => <button type="button" key={k} aria-pressed={category === k} onClick={() => setCategory(k)}>{categories[k]}</button>)}</fieldset>
    <fieldset className="et-pills"><legend>권역</legend>{regions.map(r => <button type="button" key={r} aria-pressed={region === r} onClick={() => setRegion(r)}>{r}</button>)}</fieldset>
    <p className="tb-label" role="status">{results.length ? `검색 결과 ${results.length}개국 · 국가를 선택해 준비 일정을 확인하세요.` : "조건에 맞는 국가가 없습니다."}</p>
    <ul className="et-rows">{results.map(i => <li key={i.country_code}><button type="button" onClick={() => onSelect(i.country_code)} aria-label={`${i.country_ko} 준비 일정 보기`}>
      <span className="et-country"><CountryFlag code={i.country_code} /><strong>{i.country_ko}</strong></span><span>{i.category_label} · {i.system_name}</span></button>
      <Official item={i} /><Cities item={i} onFollowLink={onFollowLink} /></li>)}</ul>
  </section>;
}
function Tool({ data, passport, onPassport, onFollowLink }: PageProps & { data: EntryToolResponse }) {
  const [code, setCode] = useState("TH");
  const [arrival, setArrival] = useState(defaultArrival);
  const picker = useRef<HTMLSelectElement>(null);
  const item = data.items.find(i => i.country_code === code) ?? data.items[0];
  const supported = passport === "KR" && data.scope.passport === "KR";
  return <>
    {supported && <div className="et-kpis">{categoryKeys.map(k => <span key={k}>{categories[k]} <strong>{data.summary[`${k}_count`]}개국</strong></span>)}</div>}
    <section className="et-calculator" aria-labelledby="et-heading"><div><h2 className="tb-sub" id="et-heading">입국 준비 일정 계산기</h2>
      <label className="et-field">여권 발급국<select aria-label="여권 발급국" className="tb-field" value={passport} onChange={e => onPassport(e.target.value)}>
        <option value="KR">대한민국 일반여권</option><option value="US">미국</option><option value="JP">일본</option><option value="GB">영국</option><option value="TW">대만</option><option value="OTHER">그 밖의 국가/지역</option></select></label>
      {supported && item && <><label className="et-field">여행 국가<select ref={picker} aria-label="여행 국가" className="tb-field" value={item.country_code} onChange={e => setCode(e.target.value)}>{data.items.map(i => <option key={i.country_code} value={i.country_code}>{i.country_ko}</option>)}</select></label>
        <div className="et-pills et-quick" role="group" aria-label="인기 국가 빠른 선택">{quick.map(c => {const i = data.items.find(x => x.country_code === c); return i && <button type="button" key={c} aria-pressed={item.country_code === c} onClick={() => setCode(c)}>{c === "FR" ? "유럽(프랑스)" : i.country_ko}</button>;})}</div>
        <label className="et-field">현지 도착 예정일<input className="tb-input" type="date" value={arrival} onChange={e => setArrival(e.target.value)} /></label></>}
    </div>
    {!supported ? <div className="et-result" role="status"><h3 className="tb-sub">공식 확인이 필요합니다</h3><p>한국 일반여권 단기 관광 이외의 입국 요건은 판정하지 않습니다. 해당 여권의 발급국과 여행 목적에 맞는 요건을 도착지 정부나 대사관에서 확인하세요.</p><a className="tb-link" href="https://www.0404.go.kr/ntnSafetyInfo/list" target="_blank" rel="noopener noreferrer">외교부 해외안전여행 ↗</a></div>
    : item ? <article className="et-result"><div aria-live="polite"><div className="et-badges"><span>{item.category_label}</span><span>{item.verified_at ? `공식 검수 ${item.verified_at}` : "공식 안내 참고"}</span></div>
      <h3 className="tb-sub et-country"><CountryFlag code={item.country_code} />{item.country_ko} · {item.system_name}</h3>
      <dl className="et-facts"><div><dt>체류 기간</dt><dd>{item.stay_label}</dd></div><div><dt>비용</dt><dd>{item.fee_label}</dd></div></dl>
      <div className="et-schedule"><b>{entrySchedule(item, arrival)}</b>{item.timing_mode !== "optional_before_arrival" && <p>{item.timing_label}</p>}{item.timing_mode === "pre_departure_recommended" && <p>처리 기간이 달라질 수 있으니 출발 전에 여유 있게 신청하세요.</p>}</div></div>
      <p>{item.summary}</p>{item.scam_warning && <span className="et-scam">유료 대행 사칭 주의</span>}<div><Official item={item} prominent /></div>
      <Cities item={item} onFollowLink={onFollowLink} /></article> : <p>비교할 국가 정보가 없습니다.</p>}
    </section>
    {supported && <><p className="tb-label et-notice">{data.scope.notice}</p><CountryIndex data={data} onSelect={c => {setCode(c); picker.current?.focus({ preventScroll: true }); picker.current?.scrollIntoView({ block: "center" });}} onFollowLink={onFollowLink} />
      <section className="et-faq"><h2 className="tb-sub">자주 묻는 질문</h2><div className="tb-faq-list">{data.faqs.map(f => <details className="tb-faq-item" key={f.question}><summary>{f.question}</summary><p>{f.answer}</p></details>)}</div></section></>}
  </>;
}
export function EntryToolPage(props: PageProps) {
  const [data, setData] = useState<EntryToolResponse | null>(null);
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    async function read() {
      try {
        const response = await fetch("/api/tools/entry", { signal: controller.signal });
        if (!response.ok) throw new Error("entry unavailable");
        const result: EntryToolResponse = await response.json();
        if (!controller.signal.aborted) { applyPageMeta(result.page_meta); setData(result); }
      } catch { if (!controller.signal.aborted) setFailed(true); }
    }
    void read();
    return () => controller.abort();
  }, [attempt]);
  return <main className="tb-wrap et-page" id="tb-main"><header><p className="tb-kicker">한국 일반여권 · 단기 관광 기준</p>
    <h1 className="tb-title" tabIndex={-1}>한국 여권 무비자 · 전자입국신고서 비교</h1>
    <p className="tb-intro">{data?.summary.total_countries ?? 24}개국 단기 관광 입국 요건·무료 공식 신고서·접수 시점 한눈에 확인</p></header>
    {data ? <Tool data={data} {...props} /> : failed ? <div className="tb-soft tb-load" role="alert"><p>입국 요건을 불러오지 못했습니다.</p><button type="button" className="tb-action" onClick={() => {setFailed(false); setAttempt(n => n + 1);}}>다시 시도</button></div>
      : <div className="tb-load" role="status"><p>공식 입국 안내를 불러오는 중입니다.</p><div className="tb-skel-card" aria-hidden="true" /></div>}
  </main>;
}

import { useEffect, useState } from "react";
import type { FlightRankingRoute, FlightsRankingResponse } from "../types";
import { trackEvent } from "../utils/analytics";
import { applyPageMeta, cityHref, type FollowLink } from "../utils/routes";
import { formatSyncTimeKst } from "../utils/time";
import { CountryFlag } from "./CountryFlag";

const REGIONS = ["전체", "동아시아", "동남아시아", "유럽", "미주", "대양주", "중동"] as const;
const won = new Intl.NumberFormat("ko-KR");
const fare = (value: number | null) => value === null ? "시세 미확인" : `약 ${won.format(value)}원`;

function RouteLinks({ route, onFollowLink, rank }: {
  route: FlightRankingRoute; onFollowLink: FollowLink; rank?: number;
}) {
  const affiliate = rank !== undefined && route.price.affiliate_url;
  const href = affiliate && /^https:\/\//i.test(affiliate) ? affiliate : route.google_flights_url;
  return <div className="tb-rank-actions">
    <a className="tb-link" href={cityHref(route.dest_id)} onClick={onFollowLink}>도시 브리핑</a>
    <a className={rank ? "tb-flight-btn tb-flight-btn-primary" : "tb-link"} href={href}
      target="_blank" rel="sponsored noopener noreferrer"
      onClick={() => trackEvent("flight_ranking_click", { city: route.dest_id, rank: rank ?? 0,
        provider: href === route.google_flights_url ? "google_flights" : "affiliate", state: route.price.state })}>
      {rank ? "항공권 보기" : "Google 항공편"} ↗
    </a>
  </div>;
}

function RankedRoute({ route, rank, onFollowLink }: { route: FlightRankingRoute; rank: number; onFollowLink: FollowLink }) {
  const p = route.price;
  return <li className="tb-rank-row">
    <div className="tb-rank-dest"><span className="tb-rank-number" aria-label={`${rank}위`}>{String(rank).padStart(2, "0")}</span>
      <div><span className="tb-rank-country"><CountryFlag code={route.country_code} /> {route.country_ko} · {route.airport_code}</span>
        <h3>{route.city_ko}</h3><span className="tb-label">{route.flight_hours_from_kr}</span></div>
    </div>
    <div className="tb-rank-fare"><span className="tb-rank-meta">
      {p.is_direct != null && <b>{p.is_direct ? "직항" : "경유"}</b>} {p.window_label || "왕복 시세"}</span>
      <strong>{fare(route.display_today_price)}</strong>
      {p.is_stale && <span className="tb-label">최근 관측 {p.observed_date}</span>}
    </div>
    <div className="tb-rank-compare" data-status={p.status}>
      <strong>{p.status_label || "비교 자료 없음"}</strong>
      {typeof p.gauge_position === "number" && <div className="tb-rank-gauge" aria-hidden="true"><i style={{ left: `${Math.min(98, Math.max(2, p.gauge_position))}%` }} /></div>}
      <span>{p.baseline_label || "연간 평균 시세"} {fare(route.display_typical_price)}</span>
    </div>
    <RouteLinks route={route} rank={rank} onFollowLink={onFollowLink} />
  </li>;
}

function RankingResults({ data, onFollowLink }: { data: FlightsRankingResponse; onFollowLink: FollowLink }) {
  const [region, setRegion] = useState<typeof REGIONS[number]>("전체");
  const [sort, setSort] = useState("diff");
  const [direct, setDirect] = useState(false);
  const eligible = data.routes.filter(r => !direct || r.price.is_direct === true);
  const forRegion = (name: string) => eligible.filter(r => name === "전체" || r.region === name);
  const filtered = forRegion(region);
  const metric = (r: FlightRankingRoute) => (sort === "diff" ? r.price.diff_pct : r.display_today_price) ?? Infinity;
  const ranked = filtered.filter(r => r.price.state === "available").sort((a, b) => metric(a) - metric(b) || a.city_ko.localeCompare(b.city_ko, "ko"));
  const missing = filtered.filter(r => r.price.state !== "available");
  const updated = data.last_sync_at || data.freshness.last_sync_at;
  return <>
    <div className="tb-rank-kpis"><span>평소보다 저렴 <strong>{data.summary.cheap_count}곳</strong></span>
      <span>수집 노선 <strong>{data.summary.available_count}/{data.summary.total_routes}</strong></span>
      <span>{data.freshness.is_stale ? "최근 수집 자료 · " : ""}{updated ? `갱신 ${formatSyncTimeKst(updated)}` : data.observed_date ? `관측 ${data.observed_date}` : "갱신 기록 없음"}</span>
    </div>
    <div className="tb-rank-controls">
      <div className="tb-rank-regions" role="group" aria-label="지역 선택">{REGIONS.map(name => <button key={name} type="button" aria-pressed={region === name} onClick={() => setRegion(name)}>
        {name} <span>{forRegion(name).length}</span></button>)}</div>
      <div className="tb-rank-options"><label>정렬 <select value={sort} onChange={e => setSort(e.target.value)}><option value="diff">평소보다 싼 순</option><option value="price">가격 낮은 순</option></select></label>
        <label><input type="checkbox" checked={direct} onChange={e => setDirect(e.target.checked)} /> 직항만 보기</label></div>
    </div>
    <section aria-labelledby="tb-rank-list"><h2 id="tb-rank-list" className="tb-sub">수집된 왕복 시세 <span className="tb-label" aria-live="polite">{ranked.length}곳</span></h2>
      {ranked.length ? <ol className="tb-rank-list">{ranked.map((route, i) => <RankedRoute key={route.dest_id} rank={i + 1} route={route} onFollowLink={onFollowLink} />)}</ol>
        : <p className="tb-rank-empty">선택한 조건에 수집된 시세가 없습니다.</p>}
    </section>
    {missing.length > 0 && <section className="tb-rank-missing"><h2 className="tb-sub">오늘 수집된 시세가 없는 노선 <span className="tb-label">{missing.length}곳</span></h2>
      <ul>{missing.map(route => <li key={route.dest_id}><div><CountryFlag code={route.country_code} /> <strong>{route.city_ko}</strong> <span className="tb-label">{route.airport_code}</span></div>
        <RouteLinks route={route} onFollowLink={onFollowLink} /></li>)}</ul>
    </section>}
    <aside className="tb-rank-notes" aria-label="시세와 제휴 안내"><h2 className="tb-sub">시세를 읽는 법</h2>
      <p>서울에서 1~30일 뒤 출발하는 왕복 일정의 직항을 우선해 수집합니다. p75(표본의 75번째 백분위수)를 활용한 참고 시세로, 결제할 때의 운임과 다를 수 있습니다.</p>
      <p data-disclosure>{data.travel_brands_disclosure}</p></aside>
  </>;
}

export function FlightsRankingPage({ onFollowLink }: { onFollowLink: FollowLink }) {
  const [data, setData] = useState<FlightsRankingResponse | null>(null);
  const [failed, setFailed] = useState(false);
  const [attempt, setAttempt] = useState(0);
  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      try {
        const response = await fetch("/api/flights/ranking", { signal: controller.signal });
        if (!response.ok) throw new Error("ranking unavailable");
        const result: FlightsRankingResponse = await response.json();
        if (controller.signal.aborted) return;
        applyPageMeta(result.page_meta);
        setData(result);
      } catch {
        if (!controller.signal.aborted) setFailed(true);
      }
    }
    void load();
    return () => controller.abort();
  }, [attempt]);
  return <main className="tb-wrap tb-ranking" id="tb-main"><header><p className="tb-kicker">항공권 순위</p>
    <h1 className="tb-title" tabIndex={-1}>지금 싼 해외 항공권 순위</h1>
    <p className="tb-intro">서울 출발 39개 해외 도시 직항 우선 왕복 시세 비교</p></header>
    {data ? <RankingResults data={data} onFollowLink={onFollowLink} /> : failed ? <div className="tb-soft tb-load" role="alert">
      <p>항공권 시세를 불러오지 못했습니다.</p><button className="tb-action" type="button" onClick={() => {setFailed(false); setAttempt(n => n + 1);}}>다시 시도</button></div>
      : <div role="status" className="tb-rank-loading"><p>노선별 시세를 불러오는 중입니다.</p><div className="tb-skel-card" aria-hidden="true" /></div>}
  </main>;
}

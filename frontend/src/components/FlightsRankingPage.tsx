import { useEffect, useState } from "react";
import type { FlightRankingRoute, FlightsRankingResponse } from "../types";
import { trackEvent } from "../utils/analytics";
import type { Lang } from "../utils/i18n";
import { applyPageMeta, cityHref, type FollowLink } from "../utils/routes";
import { formatSyncTimeKst } from "../utils/time";
import { CountryFlag } from "./CountryFlag";

const REGIONS = ["전체", "동아시아", "동남아시아", "유럽", "미주", "대양주", "중동"] as const;
const REGION_LABELS_EN: Record<string, string> = {
  전체: "All",
  동아시아: "East Asia",
  동남아시아: "Southeast Asia",
  유럽: "Europe",
  미주: "Americas",
  대양주: "Oceania",
  중동: "Middle East",
};

function formatFare(value: number | null, currency: string, lang: Lang): string {
  if (value === null) return lang === "en" ? "No cached fare" : "시세 미확인";
  const num = new Intl.NumberFormat(lang === "en" ? "en-US" : "ko-KR").format(value);
  if (currency === "KRW" && lang === "ko") return `약 ${num}원`;
  if (currency === "USD") return lang === "en" ? `~$${num}` : `약 $${num}`;
  return lang === "en" ? `~${num} ${currency}` : `약 ${num} ${currency}`;
}

function RouteLinks({
  route,
  lang,
  onFollowLink,
  rank,
}: {
  route: FlightRankingRoute;
  lang: Lang;
  onFollowLink: FollowLink;
  rank?: number;
}) {
  const en = lang === "en";
  const affiliate = rank !== undefined && route.price.affiliate_url;
  const isAffiliate = Boolean(affiliate && /^https:\/\//i.test(affiliate));
  const href = isAffiliate ? (affiliate as string) : route.google_flights_url;
  return (
    <div className="tb-rank-actions">
      <a className="tb-link" href={cityHref(route.dest_id)} onClick={onFollowLink}>
        {en ? "City briefing" : "도시 브리핑"}
      </a>
      <a
        className={rank ? "tb-flight-btn tb-flight-btn-primary" : "tb-link"}
        href={href}
        target="_blank"
        rel={isAffiliate ? "sponsored noopener noreferrer" : "noopener noreferrer"}
        onClick={() => {
          trackEvent("flight_ranking_click", {
            city: route.dest_id,
            rank: rank ?? 0,
            provider: isAffiliate ? "affiliate" : "google_flights",
            state: route.price.state,
            lang,
          });
          if (isAffiliate) {
            trackEvent("affiliate_outbound_click", {
              city: route.dest_id,
              offer_id: "flight-aviasales",
              affiliate_network: "travelpayouts",
              placement: "flights_ranking",
              rank: rank ?? 0,
              lang,
            });
          }
        }}
      >
        {rank ? (en ? "View flights" : "항공권 보기") : en ? "Google Flights" : "Google 항공편"} ↗
      </a>
    </div>
  );
}

function RankedRoute({
  route,
  rank,
  targetedDestId,
  currency,
  lang,
  onFollowLink,
}: {
  route: FlightRankingRoute;
  rank: number;
  targetedDestId?: string;
  currency: string;
  lang: Lang;
  onFollowLink: FollowLink;
}) {
  const en = lang === "en";
  const p = route.price;
  return (
    <li className="tb-rank-row" id={`route-${route.dest_id}`} data-targeted={targetedDestId === route.dest_id || undefined}>
      <div className="tb-rank-dest">
        <span className="tb-rank-number" aria-label={en ? `Rank ${rank}` : `${rank}위`}>
          {String(rank).padStart(2, "0")}
        </span>
        <div>
          <span className="tb-rank-country">
            <CountryFlag code={route.country_code} /> {en ? route.country_en : route.country_ko} · {route.airport_code}
          </span>
          <h3>{en ? route.city_en : route.city_ko}</h3>
          {!en && route.flight_hours_from_kr && <span className="tb-label">{route.flight_hours_from_kr}</span>}
        </div>
      </div>
      <div className="tb-rank-fare">
        <span className="tb-rank-meta">
          {p.is_direct != null && <b>{p.is_direct ? (en ? "Direct" : "직항") : en ? "1+ stop" : "경유 포함"}</b>}{" "}
          {p.window_label || (en ? "Round-trip" : "왕복 시세")}
        </span>
        <strong>{formatFare(route.display_today_price, currency, lang)}</strong>
        {p.observed_date && (
          <span className="tb-label">
            {p.is_stale ? (en ? "Last observed" : "최근 관측") : en ? "Observed" : "관측"} {p.observed_date}
          </span>
        )}
      </div>
      <div className="tb-rank-compare" data-status={p.status}>
        <strong>{p.status_label || (en ? "No baseline" : "비교 자료 없음")}</strong>
        {typeof p.gauge_position === "number" && (
          <div className="tb-rank-gauge" aria-hidden="true">
            <i style={{ left: `${Math.min(98, Math.max(2, p.gauge_position))}%` }} />
          </div>
        )}
        <span>
          {p.baseline_label || (en ? "Reference fare" : "기준 시세")}{" "}
          {formatFare(route.display_typical_price, currency, lang)}
        </span>
      </div>
      <RouteLinks route={route} rank={rank} lang={lang} onFollowLink={onFollowLink} />
    </li>
  );
}

function RankingResults({
  data,
  lang,
  onOrigin,
  onFollowLink,
}: {
  data: FlightsRankingResponse;
  lang: Lang;
  onOrigin: (code: string) => void;
  onFollowLink: FollowLink;
}) {
  const en = lang === "en";
  const [region, setRegion] = useState<(typeof REGIONS)[number]>("전체");
  const [sort, setSort] = useState("diff");
  const [direct, setDirect] = useState(false);
  const [targetedDestId, setTargetedDestId] = useState<string>();

  useEffect(() => {
    function focusRoute() {
      const id = /^#route-([a-z0-9-]+)$/.exec(window.location.hash)?.[1];
      setTargetedDestId(id);
      if (!id) return;
      document.getElementById(`route-${id}`)?.scrollIntoView({
        behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth",
        block: "center",
      });
    }
    focusRoute();
    window.addEventListener("hashchange", focusRoute);
    return () => window.removeEventListener("hashchange", focusRoute);
  }, [data]);

  const eligible = data.routes.filter((r) => !direct || r.price.is_direct === true);
  const forRegion = (name: string) => eligible.filter((r) => name === "전체" || r.region === name);
  const filtered = forRegion(region);
  const metric = (r: FlightRankingRoute) => (sort === "diff" ? r.price.diff_pct : r.price.today_price) ?? Infinity;
  const ranked = filtered
    .filter((r) => r.price.state === "available")
    .sort(
      (a, b) =>
        metric(a) - metric(b) ||
        (en ? a.city_en.localeCompare(b.city_en, "en") : a.city_ko.localeCompare(b.city_ko, "ko"))
    );
  const missing = filtered.filter((r) => r.price.state !== "available");
  const updated = data.last_sync_at || data.freshness.last_sync_at;
  const currency = data.origin.currency;
  const directCount = data.summary.direct_count;
  const stopsCount = data.summary.stops_count ?? data.routes.filter(
    (r) => r.price.state === "available" && r.price.is_direct === false
  ).length;

  return (
    <>
      <div className="tb-rank-kpis">
        <span>
          {en ? "Lower than typical " : "평소보다 저렴 "}
          <strong>{en ? data.summary.cheap_count : `${data.summary.cheap_count}곳`}</strong>
        </span>
        <span>
          {en ? "Routes cached " : "수집 노선 "}
          <strong>
            {data.summary.available_count}/{data.summary.total_routes}
          </strong>
        </span>
        <span>{en ? `Direct ${directCount} · 1+ stop ${stopsCount}` : `직항 ${directCount} · 경유 ${stopsCount}`}</span>
        {data.observed_date && <span>{en ? "Observed" : "관측"} {data.observed_date}</span>}
        <span>
          {data.freshness.is_stale ? (en ? "Cached snapshot · " : "최근 수집 자료 · ") : ""}
          {updated
            ? `${en ? "Updated" : "갱신"} ${formatSyncTimeKst(updated, lang)}`
            : en ? "No sync record" : "갱신 기록 없음"}
        </span>
      </div>
      <div className="tb-rank-controls">
        <div className="tb-rank-regions" role="group" aria-label={en ? "Select region" : "지역 선택"}>
          {REGIONS.map((name) => (
            <button key={name} type="button" aria-pressed={region === name} onClick={() => setRegion(name)}>
              {en ? REGION_LABELS_EN[name] : name} <span>{forRegion(name).length}</span>
            </button>
          ))}
        </div>
        <div className="tb-rank-options">
          <label>
            {en ? "Origin" : "출발지"}{" "}
            <select
              value={data.origin.origin_code}
              onChange={(e) => {
                if (window.location.hash.startsWith("#route-")) {
                  window.history.replaceState(window.history.state, "", window.location.pathname + window.location.search);
                  setTargetedDestId(undefined);
                }
                onOrigin(e.target.value);
              }}
            >
              {data.origins.map((o) => (
                <option key={o.code} value={o.code}>
                  {en ? o.name_en : o.name_ko} ({o.airport_code})
                </option>
              ))}
            </select>
          </label>
          <label>
            {en ? "Sort" : "정렬"}{" "}
            <select value={sort} onChange={(e) => setSort(e.target.value)}>
              <option value="diff">{en ? "Biggest savings" : "평소보다 싼 순"}</option>
              <option value="price">{en ? "Lowest fare" : "가격 낮은 순"}</option>
            </select>
          </label>
          <label>
            <input type="checkbox" checked={direct} onChange={(e) => setDirect(e.target.checked)} />{" "}
            {en ? "Direct only" : "직항만 보기"}
          </label>
        </div>
      </div>
      <section aria-labelledby="tb-rank-list">
        <h2 id="tb-rank-list" className="tb-sub">
          {en ? "Cached Round-Trip Fares" : "수집된 왕복 시세"}{" "}
          <span className="tb-label" aria-live="polite">
            {en ? `${ranked.length} routes` : `${ranked.length}곳`}
          </span>
        </h2>
        {ranked.length ? (
          <ol className="tb-rank-list">
            {ranked.map((route, i) => (
              <RankedRoute
                key={route.dest_id}
                rank={i + 1}
                targetedDestId={targetedDestId}
                route={route}
                currency={currency}
                lang={lang}
                onFollowLink={onFollowLink}
              />
            ))}
          </ol>
        ) : (
          <p className="tb-rank-empty">
            {en ? "No cached fares match the selected filters." : "선택한 조건에 수집된 시세가 없습니다."}
          </p>
        )}
      </section>
      {missing.length > 0 && (
        <section className="tb-rank-missing">
          <h2 className="tb-sub">
            {en ? "Routes without cached fares today" : "오늘 수집된 시세가 없는 노선"}{" "}
            <span className="tb-label">{en ? `${missing.length} routes` : `${missing.length}곳`}</span>
          </h2>
          <ul>
            {missing.map((route) => (
              <li key={route.dest_id} id={`route-${route.dest_id}`} data-targeted={targetedDestId === route.dest_id || undefined}>
                <div>
                  <CountryFlag code={route.country_code} />{" "}
                  <strong>{en ? route.city_en : route.city_ko}</strong>{" "}
                  <span className="tb-label">{route.airport_code}</span>
                </div>
                <RouteLinks route={route} lang={lang} onFollowLink={onFollowLink} />
              </li>
            ))}
          </ul>
        </section>
      )}
      <aside className="tb-rank-notes" aria-label={en ? "Fare methodology and disclosure" : "시세와 제휴 안내"}>
        <h2 className="tb-sub">{en ? "How to read these fares" : "시세를 읽는 법"}</h2>
        <p>
          {en
            ? `Daily cached (06:30 KST) direct-first round-trip fares (including stops when direct samples are scarce) departing ${data.origin.label} within 1–30 days. Route p75 reference fares are compared against each route's recent rolling median (7+ observed days) or annual p75 reference; not live checkout fares.`
            : `${data.origin.label}에서 1~30일 뒤 출발하는 왕복 일정의 직항을 우선(직항 표본 부족 시 경유 포함)해 매일 06:30 KST 기준으로 수집합니다. 노선별 p75(상위 75% 지점) 대표 시세를 최근 관측 이력 중앙값(7일 이상 축적 시) 또는 연간 기준가(p75)와 비교하며, 실시간 결제 운임과 다를 수 있습니다.`}
        </p>
        <p data-disclosure>{data.travel_brands_disclosure}</p>
      </aside>
    </>
  );
}

export function FlightsRankingPage({
  originCode,
  lang,
  onOrigin,
  onFollowLink,
}: {
  originCode: string;
  lang: Lang;
  onOrigin: (code: string) => void;
  onFollowLink: FollowLink;
}) {
  const en = lang === "en";
  const requestKey = `${originCode}/${lang}`;
  const [snapshot, setSnapshot] = useState<{ key: string; data: FlightsRankingResponse } | null>(null);
  const [errorKey, setErrorKey] = useState<string | null>(null);
  const [attempt, setAttempt] = useState(0);
  const data = snapshot?.key === requestKey ? snapshot.data : null;

  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      try {
        const params = new URLSearchParams({ from: originCode, lang });
        const response = await fetch(`/api/flights/ranking?${params}`, { signal: controller.signal });
        if (!response.ok) throw new Error("ranking unavailable");
        const result: FlightsRankingResponse = await response.json();
        if (controller.signal.aborted) return;
        applyPageMeta(result.page_meta, lang);
        setSnapshot({ key: requestKey, data: result });
      } catch {
        if (!controller.signal.aborted) setErrorKey(requestKey);
      }
    }
    setErrorKey(null);
    void load();
    return () => controller.abort();
  }, [originCode, lang, requestKey, attempt]);

  return (
    <main className="tb-wrap tb-ranking" id="tb-main">
      <header>
        <p className="tb-kicker">{en ? "Flight Fare Ranking" : "항공권 순위"}</p>
        <h1 className="tb-title" tabIndex={-1}>
          {en ? "Flight Fare Ranking" : "지금 싼 해외 항공권 순위"}
        </h1>
        <p className="tb-intro">
          {en
            ? `Direct-first (including stops) round-trip reference fares from ${data?.origin.label ?? originCode}`
            : `${data?.origin.label ?? "서울"} 출발 ${data?.summary.total_routes ?? 39}개 해외 도시 직항 우선(경유 포함) 왕복 시세 비교`}
        </p>
      </header>
      {data ? (
        <RankingResults data={data} lang={lang} onOrigin={onOrigin} onFollowLink={onFollowLink} />
      ) : errorKey === requestKey ? (
        <div className="tb-soft tb-load" role="alert">
          <p>{en ? "Failed to load flight fares." : "항공권 시세를 불러오지 못했습니다."}</p>
          <button className="tb-action" type="button" onClick={() => setAttempt((n) => n + 1)}>
            {en ? "Retry" : "다시 시도"}
          </button>
        </div>
      ) : (
        <div role="status" className="tb-rank-loading">
          <p>{en ? "Loading cached route fares..." : "노선별 시세를 불러오는 중입니다."}</p>
          <div className="tb-skel-card" aria-hidden="true" />
        </div>
      )}
    </main>
  );
}

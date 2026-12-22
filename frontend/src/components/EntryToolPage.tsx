import { useEffect, useRef, useState } from "react";
import type { EntryCategory, EntryToolItem, EntryToolResponse } from "../types";
import { trackEvent } from "../utils/analytics";
import { defaultArrival, entrySchedule } from "../utils/entryTiming";
import type { Lang } from "../utils/i18n";
import { applyPageMeta, cityHref, type FollowLink } from "../utils/routes";
import { CountryFlag } from "./CountryFlag";

const CATEGORIES_KO: Record<EntryCategory, string> = {
  pre_auth_paid: "유료 사전승인·비자",
  arrival_card_required: "무료 전자신고 필수",
  visa_free_optional: "무비자·권장/EES",
  visa_free_simple: "단순 무비자",
};
const CATEGORIES_EN: Record<EntryCategory, string> = {
  pre_auth_paid: "Paid pre-auth / visa",
  arrival_card_required: "Free e-arrival required",
  visa_free_optional: "Visa-free / optional",
  visa_free_simple: "Simple visa-free",
};
const CATEGORY_KEYS = Object.keys(CATEGORIES_KO) as EntryCategory[];
const REGIONS = ["전체", "동아시아", "동남아시아", "유럽", "미주", "대양주", "중동"] as const;
const REGION_EN: Record<string, string> = {
  전체: "All",
  동아시아: "East Asia",
  동남아시아: "Southeast Asia",
  유럽: "Europe",
  미주: "Americas",
  대양주: "Oceania",
  중동: "Middle East",
};
const QUICK = ["TH", "TW", "VN", "JP", "US", "GB", "CN", "FR"];
const normalize = (s: string) => s.toLowerCase().replace(/\s/g, "");

type PageProps = { passport: string; lang: Lang; onPassport: (code: string) => void; onFollowLink: FollowLink };

function Official({ item, lang, prominent = false }: { item: EntryToolItem; lang: Lang; prominent?: boolean }) {
  const url = item.primary_link_url;
  if (!url || !/^https:\/\//i.test(url)) return null;
  const en = lang === "en";
  return (
    <a
      className={prominent ? "tb-action" : "tb-link"}
      href={url}
      target="_blank"
      rel="noopener noreferrer"
      onClick={() =>
        trackEvent("entry_tool_official_click", {
          country: item.country_code,
          location: prominent ? "calculator" : "list",
          lang,
        })
      }
    >
      {prominent ? item.primary_link_label || (en ? "Official Government Portal" : "공식 정부 사이트") : en ? "Official portal" : "공식 사이트"} ↗
    </a>
  );
}

function Cities({ item, lang, onFollowLink }: { item: EntryToolItem; lang: Lang; onFollowLink: FollowLink }) {
  const en = lang === "en";
  return (
    <div className="et-cities" aria-label={en ? `${item.country_en} city briefings` : `${item.country_ko} 도시 브리핑`}>
      {item.cities.map((c) => (
        <a
          key={c.id}
          href={cityHref(c.id)}
          onClick={onFollowLink}
          aria-label={en ? `${c.city_en} city briefing` : `${c.city_ko} 도시 브리핑`}
        >
          {en ? c.city_en : c.city_ko} →
        </a>
      ))}
    </div>
  );
}

function CountryIndex({
  data,
  lang,
  supported,
  onSelect,
  onFollowLink,
}: {
  data: EntryToolResponse;
  lang: Lang;
  supported: boolean;
  onSelect: (c: string) => void;
  onFollowLink: FollowLink;
}) {
  const en = lang === "en";
  const categories = en ? CATEGORIES_EN : CATEGORIES_KO;
  const [category, setCategory] = useState<EntryCategory | "all">("all");
  const [region, setRegion] = useState<string>("전체");
  const [search, setSearch] = useState("");
  const term = normalize(search);
  const results = data.items.filter(
    (i) =>
      (category === "all" || i.category === category) &&
      (region === "전체" || i.region === region) &&
      [
        i.country_ko,
        i.country_en,
        i.system_name,
        i.country_code === "JP" ? "비짓재팬" : "",
        ...i.cities.flatMap((c) => [c.city_ko, c.city_en]),
      ].some((s) => normalize(s).includes(term))
  );

  return (
    <section className="et-index">
      <h2 className="tb-sub">
        {en ? `Official Portals (${data.summary.total_countries} Destinations)` : `${data.summary.total_countries}개국 전체 비교`}
      </h2>
      <label className="et-field et-search">
        {en ? "Search country, city, or system" : "국가·도시·제도명 검색"}
        <input
          type="search"
          className="tb-input"
          placeholder={en ? "e.g., TDAC, ESTA, Visit Japan, Da Nang" : "예: TDAC, ESTA, 비짓재팬, 다낭"}
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </label>
      {supported && (
        <fieldset className="et-pills">
          <legend>{en ? "Entry Category" : "입국 유형"}</legend>
          <button type="button" aria-pressed={category === "all"} onClick={() => setCategory("all")}>
            {en ? `All ${data.summary.total_countries}` : `전체 ${data.summary.total_countries}`}
          </button>
          {CATEGORY_KEYS.map((k) => (
            <button type="button" key={k} aria-pressed={category === k} onClick={() => setCategory(k)}>
              {categories[k]}
            </button>
          ))}
        </fieldset>
      )}
      <fieldset className="et-pills">
        <legend>{en ? "Region" : "권역"}</legend>
        {REGIONS.map((r) => (
          <button type="button" key={r} aria-pressed={region === r} onClick={() => setRegion(r)}>
            {en ? REGION_EN[r] : r}
          </button>
        ))}
      </fieldset>
      <p className="tb-label" role="status">
        {results.length
          ? en
            ? `${results.length} destinations · Open the official portal or city briefing.`
            : `검색 결과 ${results.length}개국 · 국가를 선택해 준비 일정을 확인하세요.`
          : en
            ? "No matching destinations found."
            : "조건에 맞는 국가가 없습니다."}
      </p>
      <ul className="et-rows">
        {results.map((i) => (
          <li key={i.country_code}>
            <button
              type="button"
              onClick={() => onSelect(i.country_code)}
              aria-label={en ? `Select ${i.country_en}` : `${i.country_ko} 준비 일정 보기`}
            >
              <span className="et-country">
                <CountryFlag code={i.country_code} />
                <strong>{en ? i.country_en : i.country_ko}</strong>
              </span>
              <span>
                {supported ? `${i.category_label} · ${i.system_name}` : i.primary_link_label}
              </span>
            </button>
            <Official item={i} lang={lang} />
            <Cities item={i} lang={lang} onFollowLink={onFollowLink} />
          </li>
        ))}
      </ul>
    </section>
  );
}

function Tool({ data, passport, lang, onPassport, onFollowLink }: PageProps & { data: EntryToolResponse }) {
  const en = lang === "en";
  const categories = en ? CATEGORIES_EN : CATEGORIES_KO;
  const [code, setCode] = useState("TH");
  const [arrival, setArrival] = useState(defaultArrival);
  const picker = useRef<HTMLSelectElement>(null);
  const item = data.items.find((i) => i.country_code === code) ?? data.items[0];
  const effectivePassport = passport || (en ? "US" : "KR");
  const supported = effectivePassport === "KR" && data.scope.passport === "KR";

  return (
    <>
      {supported && (
        <div className="et-kpis">
          {CATEGORY_KEYS.map((k) => (
            <span key={k}>
              {categories[k]} <strong>{en ? data.summary[`${k}_count`] : `${data.summary[`${k}_count`]}개국`}</strong>
            </span>
          ))}
        </div>
      )}
      <section className="et-calculator" aria-labelledby="et-heading">
        <div>
          <h2 className="tb-sub" id="et-heading">
            {en ? "Entry Timing & Portal Checker" : "입국 준비 일정 계산기"}
          </h2>
          <label className="et-field">
            {en ? "Passport nationality" : "여권 발급국"}
            <select
              aria-label={en ? "Passport nationality" : "여권 발급국"}
              className="tb-field"
              value={effectivePassport}
              onChange={(e) => onPassport(e.target.value)}
            >
              <option value="KR">{en ? "South Korea (ordinary passport)" : "대한민국 일반여권"}</option>
              <option value="US">{en ? "United States" : "미국"}</option>
              <option value="JP">{en ? "Japan" : "일본"}</option>
              <option value="GB">{en ? "United Kingdom" : "영국"}</option>
              <option value="TW">{en ? "Taiwan" : "대만"}</option>
              <option value="OTHER">{en ? "Other country / territory" : "그 밖의 국가/지역"}</option>
            </select>
          </label>
          {item && (
            <>
              <label className="et-field">
                {en ? "Destination" : "여행 국가"}
                <select
                  ref={picker}
                  aria-label={en ? "Destination" : "여행 국가"}
                  className="tb-field"
                  value={item.country_code}
                  onChange={(e) => setCode(e.target.value)}
                >
                  {data.items.map((i) => (
                    <option key={i.country_code} value={i.country_code}>
                      {en ? i.country_en : i.country_ko}
                    </option>
                  ))}
                </select>
              </label>
              <div className="et-pills et-quick" role="group" aria-label={en ? "Popular destinations" : "인기 국가 빠른 선택"}>
                {QUICK.map((c) => {
                  const found = data.items.find((x) => x.country_code === c);
                  return (
                    found && (
                      <button
                        type="button"
                        key={c}
                        aria-pressed={item.country_code === c}
                        onClick={() => setCode(c)}
                      >
                        {en ? (c === "FR" ? "Europe (France)" : found.country_en) : c === "FR" ? "유럽(프랑스)" : found.country_ko}
                      </button>
                    )
                  );
                })}
              </div>
              {supported && (
                <label className="et-field">
                  {en ? "Local arrival date" : "현지 도착 예정일"}
                  <input className="tb-input" type="date" value={arrival} onChange={(e) => setArrival(e.target.value)} />
                </label>
              )}
            </>
          )}
        </div>
        {!supported ? (
          <div className="et-result" role="status">
            <h3 className="tb-sub">{en ? "Verify via official portal" : "공식 확인이 필요합니다"}</h3>
            <p>
              {en
                ? `Curated entry timing and fee rules are verified for South Korean ordinary passports only. For your passport, confirm current visa or arrival-card requirements directly on ${item?.country_en ?? "the destination"}'s official portal below.`
                : "한국 일반여권 단기 관광 이외의 입국 요건은 판정하지 않습니다. 해당 여권의 발급국과 여행 목적에 맞는 요건을 도착지 정부나 대사관에서 확인하세요."}
            </p>
            {item && (
              <div>
                <Official item={item} lang={lang} prominent />
              </div>
            )}
            {!en && (
              <a className="tb-link" href="https://www.0404.go.kr/ntnSafetyInfo/list" target="_blank" rel="noopener noreferrer">
                외교부 해외안전여행 ↗
              </a>
            )}
            {item && <Cities item={item} lang={lang} onFollowLink={onFollowLink} />}
          </div>
        ) : item ? (
          <article className="et-result">
            <div aria-live="polite">
              <div className="et-badges">
                <span>{item.category_label}</span>
                <span>
                  {item.verified_at
                    ? en
                      ? `Verified ${item.verified_at}`
                      : `공식 검수 ${item.verified_at}`
                    : en
                      ? "Reference only"
                      : "공식 안내 참고"}
                </span>
              </div>
              <h3 className="tb-sub et-country">
                <CountryFlag code={item.country_code} />
                {en ? item.country_en : item.country_ko} · {item.system_name}
              </h3>
              <dl className="et-facts">
                <div>
                  <dt>{en ? "Stay" : "체류 기간"}</dt>
                  <dd>{item.stay_label}</dd>
                </div>
                <div>
                  <dt>{en ? "Fee" : "비용"}</dt>
                  <dd>{item.fee_label}</dd>
                </div>
              </dl>
              <div className="et-schedule">
                <b>{entrySchedule(item, arrival, lang)}</b>
                {item.timing_mode !== "optional_before_arrival" && <p>{item.timing_label}</p>}
                {item.timing_mode === "pre_departure_recommended" && (
                  <p>
                    {en
                      ? "Processing time varies; apply well ahead of departure."
                      : "처리 기간이 달라질 수 있으니 출발 전에 여유 있게 신청하세요."}
                  </p>
                )}
              </div>
            </div>
            <p>{item.summary}</p>
            {item.scam_warning && (
              <span className="et-scam">
                {en ? "Beware of paid third-party copycat sites" : "유료 대행 사칭 주의"}
              </span>
            )}
            <div>
              <Official item={item} lang={lang} prominent />
            </div>
            <Cities item={item} lang={lang} onFollowLink={onFollowLink} />
          </article>
        ) : (
          <p>{en ? "No entry data available." : "비교할 국가 정보가 없습니다."}</p>
        )}
      </section>
      <p className="tb-label et-notice">{data.scope.notice}</p>
      <CountryIndex
        data={data}
        lang={lang}
        supported={supported}
        onSelect={(c) => {
          setCode(c);
          picker.current?.focus({ preventScroll: true });
          picker.current?.scrollIntoView({ block: "center" });
        }}
        onFollowLink={onFollowLink}
      />
      <section className="et-faq">
        <h2 className="tb-sub">{en ? "FAQ" : "자주 묻는 질문"}</h2>
        <div className="tb-faq-list">
          {data.faqs.map((f) => (
            <details className="tb-faq-item" key={f.question}>
              <summary>{f.question}</summary>
              <p>{f.answer}</p>
            </details>
          ))}
        </div>
      </section>
    </>
  );
}

export function EntryToolPage(props: PageProps) {
  const en = props.lang === "en";
  const [snapshot, setSnapshot] = useState<{ lang: Lang; data: EntryToolResponse } | null>(null);
  const [failedLang, setFailedLang] = useState<Lang | null>(null);
  const [attempt, setAttempt] = useState(0);
  const data = snapshot?.lang === props.lang ? snapshot.data : null;

  useEffect(() => {
    const controller = new AbortController();
    async function read() {
      try {
        const response = await fetch(`/api/tools/entry?lang=${props.lang}`, { signal: controller.signal });
        if (!response.ok) throw new Error("entry unavailable");
        const result: EntryToolResponse = await response.json();
        if (!controller.signal.aborted) {
          applyPageMeta(result.page_meta, props.lang);
          setSnapshot({ lang: props.lang, data: result });
        }
      } catch {
        if (!controller.signal.aborted) setFailedLang(props.lang);
      }
    }
    setFailedLang(null);
    void read();
    return () => controller.abort();
  }, [props.lang, attempt]);

  return (
    <main className="tb-wrap et-page" id="tb-main">
      <header>
        <p className="tb-kicker">
          {en ? "Official Immigration Portals & KR Short-Tourism Guide" : "한국 일반여권 · 단기 관광 기준"}
        </p>
        <h1 className="tb-title" tabIndex={-1}>
          {en ? "Visa-Free & Digital Arrival Card Guide" : "한국 여권 무비자 · 전자입국신고서 비교"}
        </h1>
        <p className="tb-intro">
          {en
            ? `Check official arrival-card portals and entry rules across ${data?.summary.total_countries ?? 24} destinations`
            : `${data?.summary.total_countries ?? 24}개국 단기 관광 입국 요건·무료 공식 신고서·접수 시점 한눈에 확인`}
        </p>
      </header>
      {data ? (
        <Tool data={data} {...props} />
      ) : failedLang === props.lang ? (
        <div className="tb-soft tb-load" role="alert">
          <p>{en ? "Failed to load entry requirements." : "입국 요건을 불러오지 못했습니다."}</p>
          <button type="button" className="tb-action" onClick={() => setAttempt((n) => n + 1)}>
            {en ? "Retry" : "다시 시도"}
          </button>
        </div>
      ) : (
        <div className="tb-load" role="status">
          <p>{en ? "Loading official entry portals..." : "공식 입국 안내를 불러오는 중입니다."}</p>
          <div className="tb-skel-card" aria-hidden="true" />
        </div>
      )}
    </main>
  );
}

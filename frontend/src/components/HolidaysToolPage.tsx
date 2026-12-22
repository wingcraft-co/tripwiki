import { useEffect, useMemo, useState } from "react";
import type { HolidayToolCountry, HolidayToolEvent, HolidaysToolResponse } from "../types";
import { trackEvent } from "../utils/analytics";
import { overlapDays, plusDays } from "../utils/holidayOverlap";
import type { Lang } from "../utils/i18n";
import { applyPageMeta, cityHref, type FollowLink } from "../utils/routes";
import { formatSyncTimeKst } from "../utils/time";
import { CountryFlag } from "./CountryFlag";

type Props = { data: HolidaysToolResponse; lang: Lang; onFollowLink: FollowLink };
const REGIONS = ["동아시아", "동남아시아", "유럽", "미주", "대양주", "중동"] as const;
const REGION_EN: Record<string, string> = {
  동아시아: "East Asia",
  동남아시아: "Southeast Asia",
  유럽: "Europe",
  미주: "Americas",
  대양주: "Oceania",
  중동: "Middle East",
};
const missing = (c: HolidayToolCountry, en: boolean) =>
  c.holiday_state === "unsupported"
    ? en
      ? "Not supported"
      : "미보강"
    : c.holiday_state === "unavailable"
      ? en
        ? "Unavailable"
        : "미수집"
      : null;
const needsCheck = (c: HolidayToolCountry) => Boolean(c.holiday_state === "unsupported" || c.holiday_state === "unavailable" || c.caveat);
const normalize = (value: string) => value.toLocaleLowerCase().replace(/\s+/g, "");

function EventRow({
  event: e,
  days,
  lang,
  onFollowLink,
}: {
  event: HolidayToolEvent;
  days?: number;
  lang: Lang;
  onFollowLink: FollowLink;
}) {
  const en = lang === "en";
  const sameYear = e.start_date.slice(0, 4) === e.end_date.slice(0, 4);
  const title = en ? e.name_en || e.local_name || e.name_ko : e.name_ko;
  return (
    <li className="ht-row">
      <div className="ht-range">
        <time dateTime={e.start_date}>{e.start_date.replaceAll("-", ".")}</time>
        {e.end_date !== e.start_date && (
          <>
            {" "}
            ~ <time dateTime={e.end_date}>{e.end_date.slice(sameYear ? 5 : 0).replaceAll("-", ".")}</time>
          </>
        )}
        <span>
          {days !== undefined
            ? en
              ? `${days}d overlap`
              : `${days}일 겹침`
            : en
              ? `${e.duration_days}d break`
              : `${e.duration_days}일 연휴`}
        </span>
      </div>
      <div>
        <div className="ht-country">
          <CountryFlag code={e.country_code} />
          {en ? e.country_en : e.country_ko} · {en ? e.region_en : e.region}
        </div>
        <div className="ht-event-name">
          <strong>{title}</strong>
          {e.is_long_break && <b>{en ? "3+ day break" : "3일+ 대형 연휴"}</b>}
          {e.is_tentative && <span>{en ? "(Tentative)" : "(예정)"}</span>}
        </div>
        {e.scope_note && <p className="tb-label">{e.scope_note}</p>}
        <div className="ht-cities">
          {e.cities.map((c) => (
            <a
              key={c.id}
              href={cityHref(c.id)}
              onClick={(ev) => {
                trackEvent("holidays_tool_city_click", {
                  city: c.id,
                  location: days === undefined ? "calendar" : "overlap",
                  lang,
                });
                onFollowLink(ev);
              }}
              aria-label={en ? `${c.city_en} city briefing` : `${c.city_ko} 도시 브리핑`}
            >
              {en ? c.city_en : c.city_ko} →
            </a>
          ))}
        </div>
      </div>
    </li>
  );
}

function Checker({ data, lang, onFollowLink }: Props) {
  const en = lang === "en";
  const [start, setStart] = useState(() => plusDays(data.reference_date, 30));
  const [end, setEnd] = useState(() => plusDays(data.reference_date, 34));
  const [code, setCode] = useState("");
  const country = data.countries.find((c) => c.country_code === code);
  const unknown = country && missing(country, en);
  const valid = Boolean(start && end && start <= end);
  const matches =
    valid && !unknown
      ? data.events.flatMap((e) => {
          if (code && e.country_code !== code) return [];
          const days = overlapDays(start, end, e.start_date, e.end_date);
          return days ? [{ event: e, days }] : [];
        })
      : [];
  const warningCountries = data.countries.filter(needsCheck);
  const missingCount = warningCountries.filter((c) => missing(c, en)).length;
  const caveatNames = warningCountries.filter((c) => c.caveat).map((c) => (en ? c.country_en : c.country_ko));
  function changed(field: string, target = code) {
    trackEvent("holidays_tool_check", { field, country: target || "all", lang });
  }

  return (
    <section className="ht-check" aria-labelledby="ht-check-title">
      <div>
        <h2 className="tb-sub" id="ht-check-title">
          {en ? "Check Holidays Overlapping Your Trip" : "내 일정과 겹치는 연휴"}
        </h2>
        <p className="tb-label">
          {en ? "Local destination dates · inclusive of start and end" : "현지 날짜 기준 · 출발일과 귀국일 포함"}
        </p>
        <div className="ht-fields">
          <label>
            {en ? "Departure" : "출발일"}
            <input
              className="tb-input"
              type="date"
              value={start}
              onChange={(ev) => {
                setStart(ev.target.value);
                changed("start");
              }}
            />
          </label>
          <label>
            {en ? "Return" : "귀국일"}
            <input
              className="tb-input"
              type="date"
              min={start || undefined}
              value={end}
              onChange={(ev) => {
                setEnd(ev.target.value);
                changed("end");
              }}
            />
          </label>
          <label>
            {en ? "Country" : "대상 국가"}
            <select
              className="tb-field"
              aria-label={en ? "Country" : "대상 국가"}
              value={code}
              onChange={(ev) => {
                setCode(ev.target.value);
                changed("country", ev.target.value);
              }}
            >
              <option value="">
                {en
                  ? `Check all ${data.summary.total_countries} destinations`
                  : `전체 ${data.summary.total_countries}개국 한꺼번에 확인`}
              </option>
              {data.countries.map((c) => (
                <option key={c.country_code} value={c.country_code}>
                  {en ? c.country_en : c.country_ko}
                </option>
              ))}
            </select>
          </label>
        </div>
      </div>
      <div className="ht-result">
        <p className="tb-kicker">{en ? "Overlap Result" : "일정 대조 결과"}</p>
        <h3 role="status">
          {unknown
            ? en
              ? `${country.country_en} (${unknown}) — verify on official calendar`
              : `${country.country_ko} ${unknown} — 현지 공식 달력 별도 확인 필요`
            : !start || !end
              ? en
                ? "Enter both departure and return dates."
                : "출발일과 귀국일을 입력하세요."
              : !valid
                ? en
                  ? "Return date must be on or after departure date."
                  : "귀국일을 출발일과 같거나 이후로 선택하세요."
                : matches.length
                  ? en
                    ? `Overlaps with ${matches.length} listed holiday(s)`
                    : `수집된 연휴 ${matches.length}건과 겹칩니다`
                  : en
                    ? "No overlapping holidays in the listed feed."
                    : "수집된 목록에서 겹치는 연휴가 없습니다."}
        </h3>
        {matches.length > 0 && (
          <ul>
            {matches.map((m) => (
              <EventRow key={m.event.id} {...m} lang={lang} onFollowLink={onFollowLink} />
            ))}
          </ul>
        )}
        {country?.caveat && <p className="ht-warning">{country.caveat}</p>}
        {!code && warningCountries.length > 0 && (
          <p className="ht-warning">
            {en
              ? `${missingCount} destination(s) unsupported/unavailable.${caveatNames.length ? ` Special caveats: ${caveatNames.join(", ")}.` : ""} `
              : `미보강·미수집 ${missingCount}개국.${caveatNames.length ? ` 별도 주의: ${caveatNames.join(", ")}.` : ""} `}
            <a href="#ht-notes" className="tb-link">
              {en ? "Official calendars & caveats ↓" : "공식 달력·주의 사항 ↓"}
            </a>
          </p>
        )}
      </div>
    </section>
  );
}

function Calendar({ data, lang, onFollowLink }: Props) {
  const en = lang === "en";
  const [month, setMonth] = useState("");
  const [region, setRegion] = useState("");
  const [longOnly, setLongOnly] = useState(false);
  const [search, setSearch] = useState("");
  const index = useMemo(() => {
    return [...data.events]
      .sort((a, b) => a.start_date.localeCompare(b.start_date))
      .map((event) => ({
        event,
        text: normalize(
          [
            event.country_ko,
            event.country_en,
            event.name_ko,
            event.name_en,
            event.local_name,
            // Search alias only: never synthesize a multi-day closure from these dates.
            event.country_code === "JP" && ["04-29", "05-03", "05-04", "05-05"].includes(event.start_date.slice(5))
              ? "골든위크 Golden Week"
              : "",
            ...event.cities.flatMap((c) => [c.city_ko, c.city_en]),
          ].join(" ")
        ),
      }));
  }, [data]);
  const term = normalize(search);
  const rows = index.filter(
    ({ event: e, text }) =>
      (!region || region === e.region) &&
      (!month || (e.month <= month && e.end_date.slice(0, 7) >= month)) &&
      (!longOnly || e.is_long_break) &&
      text.includes(term)
  );

  return (
    <section className="ht-section">
      <h2 className="tb-section-title">{en ? "Monthly Holiday Calendar" : "월별 연휴 캘린더"}</h2>
      <label className="ht-search">
        {en ? "Search country, city, or holiday" : "국가·도시·연휴명 검색"}
        <input
          type="search"
          className="tb-input"
          value={search}
          placeholder={en ? "e.g., Lunar New Year, Songkran, Golden Week" : "예: 춘절, 뗏, 송끄란"}
          onChange={(e) => setSearch(e.target.value)}
        />
      </label>
      <fieldset className="ht-filters">
        <legend>{en ? "Month" : "월 선택"}</legend>
        <div className="ht-months">
          {["", ...data.summary.months].map((m) => (
            <button type="button" key={m} aria-pressed={m === month} onClick={() => setMonth(m)}>
              {m || (en ? "All" : "전체")}
            </button>
          ))}
        </div>
      </fieldset>
      <fieldset className="ht-filters">
        <legend>{en ? "Region" : "권역"}</legend>
        <div>
          {["", ...REGIONS].map((r) => (
            <button type="button" key={r} aria-pressed={r === region} onClick={() => setRegion(r)}>
              {r ? (en ? REGION_EN[r] : r) : en ? "All" : "전체"}
            </button>
          ))}
        </div>
      </fieldset>
      <label className="ht-toggle">
        <input type="checkbox" checked={longOnly} onChange={(e) => setLongOnly(e.target.checked)} />{" "}
        {en ? "3+ day long breaks only" : "3일+ 대형 연휴만 보기"}
      </label>
      <p className="tb-label" role="status">
        {rows.length
          ? en
            ? `${rows.length} holidays · sorted by start date`
            : `검색 결과 ${rows.length}건 · 시작일순`
          : en
            ? "No listed holidays match the selected filters."
            : "조건에 맞는 수집 일정이 없습니다."}
      </p>
      <ul className="ht-calendar">
        {rows.map(({ event }) => (
          <EventRow key={event.id} event={event} lang={lang} onFollowLink={onFollowLink} />
        ))}
      </ul>
    </section>
  );
}

function Contents({ data, lang, onFollowLink }: Props) {
  const en = lang === "en";
  const s = data.summary;
  return (
    <>
      <dl className="ht-stats">
        <div>
          <dt>{en ? "Covered" : "수집 국가"}</dt>
          <dd>
            {s.covered_countries}/{s.total_countries}
          </dd>
        </div>
        <div>
          <dt>{en ? "3+ Day Breaks" : "3일+ 대형 연휴"}</dt>
          <dd>{en ? s.long_break_count : `${s.long_break_count}건`}</dd>
        </div>
        <div>
          <dt>{en ? "Upcoming" : "예정 공휴일"}</dt>
          <dd>{en ? s.total_events : `${s.total_events}건`}</dd>
        </div>
        <div>
          <dt>{en ? "Last Sync" : "갱신 기준 시각"}</dt>
          <dd>{data.last_sync_at ? formatSyncTimeKst(data.last_sync_at, lang) : en ? "Not synced yet" : "수집 시각 미확인"}</dd>
        </div>
      </dl>
      <p className="tb-label ht-sync">
        {en ? `Calendar reference ${data.reference_date}` : `달력 기준일 ${data.reference_date}`}
        {data.freshness.label && ` · ${data.freshness.label}`}
      </p>
      <Checker data={data} lang={lang} onFollowLink={onFollowLink} />
      <Calendar data={data} lang={lang} onFollowLink={onFollowLink} />
      <section className="ht-section" id="ht-notes">
        <h2 className="tb-sub">
          {en ? "Destinations Requiring Official Calendar Checks" : "현지 공식 달력 확인이 필요한 국가"}
        </h2>
        <p className="tb-label">
          {en
            ? "Unsupported or unavailable does not mean no holidays. Moon-sighting Islamic holidays can shift."
            : "미보강·미수집은 공휴일이 없다는 뜻이 아닙니다. 이슬람 명절은 현지 발표에 따라 달라질 수 있습니다."}
        </p>
        <ul>
          {data.countries.filter(needsCheck).map((c) => (
            <li key={c.country_code}>
              <strong>
                {en ? c.country_en : c.country_ko} · {missing(c, en) || (en ? "Date caveat" : "일정 주의")}
              </strong>
              <p>{c.caveat || (en ? "Check the official local holiday calendar separately." : "현지 공식 달력을 별도로 확인하세요.")}</p>
              {c.source ? (
                <a className="tb-link" href={c.source.url} target="_blank" rel="noopener noreferrer">
                  {c.source.label} ↗{c.source.verified_at && (en ? ` · Verified ${c.source.verified_at}` : ` · 검수 ${c.source.verified_at}`)}
                </a>
              ) : (
                <span className="tb-label">{en ? "No official source link registered" : "등록된 공식 출처 링크 없음"}</span>
              )}
            </li>
          ))}
        </ul>
      </section>
      <section className="ht-section">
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

export function HolidaysToolPage({ lang, onFollowLink }: { lang: Lang; onFollowLink: FollowLink }) {
  const en = lang === "en";
  const [snapshot, setSnapshot] = useState<{ lang: Lang; data: HolidaysToolResponse } | null>(null);
  const [failedLang, setFailedLang] = useState<Lang | null>(null);
  const [attempt, setAttempt] = useState(0);
  const data = snapshot?.lang === lang ? snapshot.data : null;

  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      try {
        const res = await fetch(`/api/tools/holidays?lang=${lang}`, { signal: controller.signal });
        if (!res.ok) throw new Error("holidays unavailable");
        const result: HolidaysToolResponse = await res.json();
        if (!controller.signal.aborted) {
          applyPageMeta(result.page_meta, lang);
          setSnapshot({ lang, data: result });
        }
      } catch {
        if (!controller.signal.aborted) setFailedLang(lang);
      }
    }
    setFailedLang(null);
    void load();
    return () => controller.abort();
  }, [lang, attempt]);

  return (
    <main id="tb-main" className="tb-wrap ht-page">
      <header>
        <p className="tb-kicker">{en ? "Travel Prep Tool · Local Calendar" : "여행 준비 도구 · 현지 달력"}</p>
        <h1 className="tb-title" tabIndex={-1}>
          {en ? "Global Public Holidays Calendar" : "해외여행 현지 주요 연휴 캘린더"}
        </h1>
        <p className="tb-intro">
          {en
            ? `Compare major breaks across ${data?.summary.total_countries ?? 24} destinations and check overlaps with your travel dates`
            : `${data?.summary.total_countries ?? 24}개국 대형 연휴·공휴일 한눈에 비교하고 내 여행 일정 겹침 즉시 확인`}
        </p>
      </header>
      {data ? (
        <Contents data={data} lang={lang} onFollowLink={onFollowLink} />
      ) : failedLang === lang ? (
        <div className="tb-soft tb-load" role="alert">
          <p>{en ? "Failed to load local holiday calendar." : "현지 달력을 불러오지 못했습니다."}</p>
          <button className="tb-action" type="button" onClick={() => setAttempt((n) => n + 1)}>
            {en ? "Retry" : "다시 시도"}
          </button>
        </div>
      ) : (
        <div className="tb-load" role="status">
          <p>{en ? "Loading upcoming local holidays..." : "현지 연휴 일정을 불러오는 중입니다."}</p>
          <div className="tb-skel-card" aria-hidden="true" />
        </div>
      )}
    </main>
  );
}

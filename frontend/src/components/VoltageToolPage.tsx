import { useEffect, useRef, useState } from "react";
import type { VoltageToolItem, VoltageToolResponse } from "../types";
import { trackEvent } from "../utils/analytics";
import type { Lang } from "../utils/i18n";
import { applyPageMeta, cityHref, type FollowLink } from "../utils/routes";
import { CountryFlag } from "./CountryFlag";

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
const DEVICES = ["charger", "heat", "strip"] as const;
type Device = (typeof DEVICES)[number];
const FITS = ["all", "adapter_needed", "partial", "compatible", "voltage_mismatch"] as const;
type FitFilter = (typeof FITS)[number];

function pinLabel(fit: VoltageToolItem["pin_fit"], en: boolean) {
  if (en) {
    return { adapter_needed: "Adapter required", partial: "Partial fit · adapter recommended", compatible: "No adapter needed" }[fit];
  }
  return { adapter_needed: "어댑터 필수", partial: "일부 호환 · 어댑터 권장", compatible: "어댑터 불필요" }[fit];
}

function fitFilterLabel(fit: FitFilter, en: boolean) {
  if (en) {
    return {
      all: "All",
      adapter_needed: "Adapter required",
      partial: "Partial fit",
      compatible: "No adapter",
      voltage_mismatch: "Voltage mismatch",
    }[fit];
  }
  return {
    all: "전체",
    adapter_needed: "어댑터 필수",
    partial: "일부 호환·권장",
    compatible: "어댑터 불필요",
    voltage_mismatch: "전압 다름 주의",
  }[fit];
}

function deviceLabel(device: Device, originVoltage: number, en: boolean) {
  if (en) {
    return {
      charger: "Phone / laptop charger",
      heat: `Single-voltage hair tool (${originVoltage}V)`,
      strip: "Home power strip",
    }[device];
  }
  return {
    charger: "스마트폰·노트북 충전기",
    heat: `고열 기기 (드라이기·고데기, ${originVoltage}V)`,
    strip: "출발국 멀티탭",
  }[device];
}

function CheckResult({
  data,
  city,
  checked,
  lang,
  onFollowLink,
}: {
  data: VoltageToolResponse;
  city: VoltageToolItem;
  checked: Device[];
  lang: Lang;
  onFollowLink: FollowLink;
}) {
  const en = lang === "en";
  const adapter = data.adapter_item;
  const mismatch = city.electrical_fit === "voltage_mismatch";
  const disclosure = data.adapter_disclosure || data.coupang_disclosure;
  const originV = data.origin.voltage;
  return (
    <div className="tb-voltage-result">
      <div aria-live="polite" aria-atomic="true">
        <div className="tb-v-location">
          <CountryFlag code={city.country_code} /> {en ? city.country_en : city.country_ko} · {en ? city.city_en : city.city_ko}
        </div>
        <h3 className="tb-v-verdict" data-fit={city.pin_fit}>
          {pinLabel(city.pin_fit, en)}
        </h3>
        <p className="tb-v-spec">
          <strong>{city.voltage_num ? `${city.voltage_num}V` : city.voltage || (en ? "Voltage unknown" : "전압 미확인")}</strong>
          <span>{city.frequency_hz ? `${city.frequency_hz}Hz` : en ? "Check frequency locally" : "주파수 현지 확인"}</span>
        </p>
        <div className="tb-v-plugs" aria-label={en ? "Local plug types" : "현지 플러그 타입"}>
          {city.plug_types.map((p) => (
            <span key={p}>{en ? `Type ${p}` : `${p} 타입`}</span>
          ))}
        </div>
        <p>{city.plug_note}</p>
        <p className="tb-v-caution">
          {mismatch
            ? en
              ? "Voltage differs from your home country. "
              : "출발국과 전압이 다릅니다. "
            : city.electrical_fit === "check_label"
              ? en
                ? "Check your device's input voltage label. "
                : "입력 전압 확인이 필요합니다. "
              : ""}
          {en
            ? "A plug adapter only changes pin shape—it does not convert voltage or frequency."
            : "어댑터는 핀 모양만 바꾸며 전압이나 주파수를 바꾸지 않습니다."}
        </p>
        <ul className="tb-v-advice">
          {checked.includes("charger") && (
            <li>
              <strong>{en ? "Chargers" : "충전기"}</strong>{" "}
              {en
                ? "Check that the label reads INPUT 100–240V and covers the local frequency. If so, a pin adapter is enough."
                : "라벨의 INPUT이 100~240V이고 현지 주파수를 지원하는지 확인하세요. 두 조건을 만족하면 핀 모양만 맞추면 됩니다."}
            </li>
          )}
          {checked.includes("heat") && (
            <li>
              {mismatch && <b className="tb-v-warning">{en ? "Adapter alone is not safe" : "어댑터만으로는 해결 불가"}</b>}
              <strong>{en ? "High-heat appliances" : "고열 기기"}</strong>{" "}
              {en
                ? `If rated for ${originV}V only, do not plug directly into a different voltage grid. Prefer dual-voltage gear or hotel-provided dryers.`
                : `${originV}V 전용이라면 현지 전압·주파수와 정격이 일치할 때만 사용하세요. 다르면 현지 대여나 프리볼트 제품을 우선하고, 변압기는 제조사가 허용한 용량·사용 조건을 확인하세요.`}
            </li>
          )}
          {checked.includes("strip") && (
            <li>
              <strong>{en ? "Power strips" : "멀티탭"}</strong>{" "}
              {en
                ? "Plugging a strip into an adapter never converts voltage. Verify grounding, rated wattage/voltage, and avoid plugging high-heat appliances together."
                : "어댑터 1개에 연결해도 전압은 그대로입니다. 접지 호환, 멀티탭·어댑터 각각의 정격과 기기 합산 전력을 확인하고 고열 기기를 함께 꽂지 마세요."}
            </li>
          )}
        </ul>
      </div>
      <a className="tb-link" href={cityHref(city.dest_id)} onClick={onFollowLink}>
        {en ? "Open city briefing →" : "도시 브리핑 보기 →"}
      </a>
      {city.pin_fit !== "compatible" && adapter && /^https:\/\//i.test(adapter.url) && disclosure && (
        <aside className="tb-v-product">
          <p data-disclosure>{disclosure}</p>
          <strong>{adapter.name}</strong>
          <p>{adapter.reason}</p>
          <a
            className="tb-link"
            href={adapter.url}
            target="_blank"
            rel="sponsored noopener noreferrer"
            onClick={() =>
              trackEvent("voltage_tool_affiliate_click", {
                origin: data.origin.code,
                city: city.dest_id,
                item_id: adapter.id,
                lang,
              })
            }
          >
            {en ? "Check universal adapter ↗" : "멀티어댑터 확인 ↗"}
          </a>
        </aside>
      )}
    </div>
  );
}

function CityIndex({
  items,
  lang,
  onSelect,
  onFollowLink,
}: {
  items: VoltageToolItem[];
  lang: Lang;
  onSelect: (id: string) => void;
  onFollowLink: FollowLink;
}) {
  const en = lang === "en";
  const [search, setSearch] = useState("");
  const [fit, setFit] = useState<FitFilter>("all");
  const [region, setRegion] = useState<string>("전체");
  const term = search.trim().toLowerCase();
  const plug = /^(?:type\s*)?([a-o])(?:\s*타입)?$/i.exec(term)?.[1]?.toUpperCase();
  const found = items.filter(
    (c) =>
      (region === "전체" || region === c.region) &&
      (fit === "all" || fit === c.pin_fit || fit === c.electrical_fit) &&
      (plug
        ? c.plug_types.includes(plug)
        : [c.country_ko, c.country_en, c.city_ko, c.city_en, c.country_code].some((text) =>
            text.toLowerCase().includes(term)
          ))
  );
  return (
    <section className="tb-v-index">
      <h2 className="tb-sub">{en ? `Compare All ${items.length} Cities` : `${items.length}개 도시 전체 비교`}</h2>
      <label className="tb-v-search">
        {en ? "Search country, city, or plug type" : "국가·도시·플러그 타입 검색"}
        <input
          className="tb-input"
          type="search"
          placeholder={en ? "e.g., Japan, Tokyo, Type G" : "예: 일본, 도쿄, G 타입"}
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </label>
      <fieldset className="tb-v-filters">
        <legend>{en ? "Compatibility" : "핀·전압 판정"}</legend>
        {FITS.map((key) => (
          <button type="button" key={key} aria-pressed={fit === key} onClick={() => setFit(key)}>
            {fitFilterLabel(key, en)}
          </button>
        ))}
      </fieldset>
      <fieldset className="tb-v-filters">
        <legend>{en ? "Region" : "권역"}</legend>
        {REGIONS.map((r) => (
          <button type="button" key={r} aria-pressed={r === region} onClick={() => setRegion(r)}>
            {en ? REGION_EN[r] : r}
          </button>
        ))}
      </fieldset>
      <p className="tb-label tb-v-count" role="status">
        {found.length
          ? en
            ? `${found.length} matching cities · Select a city to inspect above.`
            : `검색 결과 ${found.length}곳 · 도시를 선택하면 위에서 판정을 확인할 수 있습니다.`
          : en
            ? "No matching cities found."
            : "조건에 맞는 도시가 없습니다."}
      </p>
      <ul className="tb-v-list">
        {found.map((c) => (
          <li key={c.dest_id}>
            <button
              type="button"
              onClick={() => onSelect(c.dest_id)}
              aria-label={en ? `Check ${c.city_en}` : `${c.city_ko} 즉시 판정`}
            >
              <span>
                <CountryFlag code={c.country_code} />
                <strong>{en ? c.city_en : c.city_ko}</strong> {en ? c.country_en : c.country_ko}
              </span>
              <span>
                {c.voltage} · {en ? `Type ${c.plug_types.join("/")}` : `${c.plug_types.join("/")} 타입`}
              </span>
              <span className="tb-v-pin" data-fit={c.pin_fit}>
                {pinLabel(c.pin_fit, en)}
              </span>
            </button>
            <a
              className="tb-link"
              href={cityHref(c.dest_id)}
              onClick={onFollowLink}
              aria-label={en ? `${c.city_en} city briefing` : `${c.city_ko} 도시 브리핑`}
            >
              {en ? "Briefing" : "도시 브리핑"}
            </a>
          </li>
        ))}
      </ul>
    </section>
  );
}

export function VoltageToolPage({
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
  const [snapshot, setSnapshot] = useState<{ key: string; data: VoltageToolResponse } | null>(null);
  const [errorKey, setErrorKey] = useState<string | null>(null);
  const [attempt, setAttempt] = useState(0);
  const [cityId, setCityId] = useState("jp-tokyo");
  const [checked, setChecked] = useState<Device[]>(["charger"]);
  const destination = useRef<HTMLSelectElement>(null);
  const data = snapshot?.key === requestKey ? snapshot.data : null;
  const city = data?.items.find((c) => c.dest_id === cityId) || data?.items[0];

  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      try {
        const params = new URLSearchParams({ from: originCode, lang });
        const response = await fetch(`/api/tools/voltage?${params}`, { signal: controller.signal });
        if (!response.ok) throw new Error("voltage unavailable");
        const result: VoltageToolResponse = await response.json();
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
    <main id="tb-main" className="tb-wrap tb-voltage">
      <header>
        <p className="tb-kicker">{en ? "Travel Prep Tool" : "여행 준비 도구"}</p>
        <h1 tabIndex={-1} className="tb-title">
          {en ? "Global Voltage & Plug Adapter Checker" : "국가별 전압 · 돼지코 어댑터 판정기"}
        </h1>
        <p className="tb-intro">
          {en
            ? `Compare plug fit and voltage across ${data?.summary.total_countries ?? 24} countries (${data?.summary.total_cities ?? 39} cities) from your home grid`
            : `출발국 기준 ${data?.summary.total_countries ?? 24}개국 ${data?.summary.total_cities ?? 39}개 도시 플러그 호환·전압 즉시 비교`}
        </p>
      </header>
      {data && (
        <div className="tb-v-kpis">
          {(
            [
              [en ? "Adapter required" : "어댑터 필수", data.summary.adapter_needed_count],
              [en ? "Partial fit" : "일부 호환·권장", data.summary.partial_count],
              [en ? "No adapter" : "어댑터 불필요", data.summary.compatible_count],
              [en ? "Voltage mismatch" : "전압 다름 주의", data.summary.voltage_mismatch_count],
            ] as const
          ).map(([label, n]) => (
            <span key={label}>
              {label} <strong>{en ? n : `${n}곳`}</strong>
            </span>
          ))}
        </div>
      )}
      <section className="tb-v-check" aria-labelledby="tb-v-check-title">
        <div>
          <h2 id="tb-v-check-title" className="tb-sub">
            {en ? "Instant Device Check" : "내 기기 즉시 판정"}
          </h2>
          {snapshot && (
            <label className="tb-v-field">
              {en ? "Home country" : "출발국"}
              <select
                aria-label={en ? "Home country" : "출발국"}
                className="tb-field"
                value={data?.origin.code ?? originCode}
                onChange={(e) => onOrigin(e.target.value)}
              >
                {snapshot.data.origins.map((o) => (
                  <option key={o.code} value={o.code}>
                    {en ? o.country_name_en : o.country_name_ko} · {o.voltage}V
                  </option>
                ))}
              </select>
            </label>
          )}
          {city && data && (
            <>
              <label className="tb-v-field">
                {en ? "Destination" : "여행지"}
                <select
                  aria-label={en ? "Destination" : "여행지"}
                  className="tb-field"
                  ref={destination}
                  value={city.dest_id}
                  onChange={(e) => setCityId(e.target.value)}
                >
                  {data.items.map((c) => (
                    <option key={c.dest_id} value={c.dest_id}>
                      {en ? `${c.city_en} · ${c.country_en}` : `${c.city_ko} · ${c.country_ko}`}
                    </option>
                  ))}
                </select>
              </label>
              <fieldset className="tb-v-devices">
                <legend>
                  {en ? "Devices you are packing" : "가져갈 기기"}{" "}
                  <small>{en ? "Select multiple" : "여러 개 선택 가능"}</small>
                </legend>
                {DEVICES.map((key) => (
                  <label key={key}>
                    <input
                      type="checkbox"
                      checked={checked.includes(key)}
                      onChange={(e) =>
                        setChecked(e.target.checked ? [...checked, key] : checked.filter((d) => d !== key))
                      }
                    />
                    {deviceLabel(key, data.origin.voltage, en)}
                  </label>
                ))}
              </fieldset>
            </>
          )}
        </div>
        {data ? (
          city ? (
            <CheckResult data={data} city={city} checked={checked} lang={lang} onFollowLink={onFollowLink} />
          ) : (
            <p>{en ? "No destinations to compare for this origin." : "이 출발국에는 비교할 도시가 없습니다."}</p>
          )
        ) : errorKey === requestKey ? (
          <div role="alert">
            <p>{en ? "Failed to load voltage data." : "전압 정보를 불러오지 못했습니다."}</p>
            <button className="tb-action" type="button" onClick={() => setAttempt((n) => n + 1)}>
              {en ? "Retry" : "다시 시도"}
            </button>
          </div>
        ) : (
          <div className="tb-v-loading" role="status">
            <p>{en ? "Loading voltage and plug data..." : "출발국 기준 전압 정보를 불러오는 중입니다."}</p>
            <span className="tb-skel-bar tb-skel-h1" aria-hidden="true" />
          </div>
        )}
      </section>
      {data && (
        <>
          <CityIndex
            items={data.items}
            lang={lang}
            onSelect={(id) => {
              setCityId(id);
              destination.current?.focus({ preventScroll: true });
              destination.current?.scrollIntoView({ block: "center" });
            }}
            onFollowLink={onFollowLink}
          />
          <section className="tb-v-faq">
            <h2 className="tb-sub">{en ? "FAQ" : "자주 묻는 질문"}</h2>
            <div className="tb-faq-list">
              {data.faqs.map((f) => (
                <details key={f.question} className="tb-faq-item">
                  <summary>{f.question}</summary>
                  <p>{f.answer}</p>
                </details>
              ))}
            </div>
          </section>
        </>
      )}
    </main>
  );
}

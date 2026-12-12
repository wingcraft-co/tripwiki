import type { CityGuide, DestinationDetail, FxInfo } from "../types";
import { cityName, type Lang } from "../utils/i18n";
import { trackEvent } from "../utils/analytics";

function roundOriginValue(value: number, currency: string, lang: Lang): string {
  const intFmt = new Intl.NumberFormat(lang === "en" ? "en-US" : "ko-KR", { maximumFractionDigits: 0 });
  const decFmt = new Intl.NumberFormat(lang === "en" ? "en-US" : "ko-KR", { maximumFractionDigits: 1 });
  if (currency === "KRW") {
    const step = value >= 1000 ? 100 : 10;
    const rounded = Math.max(step, Math.round(value / step) * step);
    return lang === "en" ? `KRW ${intFmt.format(rounded)}` : `${intFmt.format(rounded)}원`;
  }
  if (currency === "JPY") {
    const rounded = Math.max(10, Math.round(value / 10) * 10);
    return lang === "en" ? `¥${intFmt.format(rounded)}` : `${intFmt.format(rounded)}엔`;
  }
  if (value >= 10) return intFmt.format(Math.round(value));
  return decFmt.format(Math.round(value * 10) / 10);
}

function formatConvertedRange(rangeText: string, fx: FxInfo | null, lang: Lang): string | null {
  if (!fx || !Number.isFinite(fx.one_dest_in_origin) || fx.one_dest_in_origin <= 0) return null;
  if (fx.dest_currency === fx.origin_currency) return null;
  const match = rangeText
    .trim()
    .match(/^([A-Z]{3})\s+([\d,]+(?:\.\d+)?)(?:\s*~\s*([\d,]+(?:\.\d+)?))?$/);
  if (!match || match[1] !== fx.dest_currency) return null;

  const low = Number(match[2].replace(/,/g, "")) * fx.one_dest_in_origin;
  const high = match[3] ? Number(match[3].replace(/,/g, "")) * fx.one_dest_in_origin : null;
  if (!Number.isFinite(low) || (high !== null && !Number.isFinite(high))) return null;

  const prefix = fx.origin_currency === "KRW" || fx.origin_currency === "JPY" ? "" : fx.origin_symbol;
  const lowStr = `${prefix}${roundOriginValue(low, fx.origin_currency, lang)}`;
  const approx = lang === "en" ? "approx. " : "약 ";
  if (high === null) return `${approx}${lowStr}`;
  const highStr = `${prefix}${roundOriginValue(high, fx.origin_currency, lang)}`;
  return lowStr === highStr ? `${approx}${lowStr}` : `${approx}${lowStr}~${highStr}`;
}

export function CityGuideSection({
  destination,
  guide,
  fx,
  lang = "ko",
}: {
  destination: DestinationDetail;
  guide: CityGuide | null;
  fx: FxInfo | null;
  lang?: Lang;
}) {
  if (!guide) return null;
  const en = lang === "en";

  return (
    <section aria-labelledby="tb-guide-heading" className="tb-guide">
      <div className="tb-inline-between tb-guide-header">
        <h2 id="tb-guide-heading" className="tb-sub">
          {en ? "Airport Transfers & Local Prices" : "공항 이동과 체감 물가"}
        </h2>
      </div>

      <div className="tb-guide-columns">
        <div className="tb-guide-col">
          <div className="tb-guide-block">
            <h3 className="tb-guide-sub">{en ? "Airport to City Center" : "공항에서 시내 이동"}</h3>
            <ul className="tb-transfer-list">
              {guide.airport_transfers.map((item) => (
                <li key={item.airport} className="tb-transfer-item">
                  <p className="tb-transfer-airport">{item.airport}</p>
                  <p className="tb-transfer-mode">{item.mode}</p>
                  <dl className="tb-transfer-meta">
                    <div>
                      <dt>{en ? "Time" : "소요"}</dt>
                      <dd>{item.duration}</dd>
                    </div>
                    <div>
                      <dt>{en ? "Fare" : "운임"}</dt>
                      <dd>{item.fare}</dd>
                    </div>
                  </dl>
                  <p className="tb-label tb-transfer-note">{item.note}</p>
                </li>
              ))}
            </ul>
          </div>

          <div className="tb-guide-block">
            <h3 className="tb-guide-sub">{en ? "Heads-Up Before Arrival" : "도착 전 현장 주의"}</h3>
            <ul className="tb-pitfall-list">
              {guide.local_pitfalls.map((pitfall) => (
                <li key={pitfall.when}>
                  <strong className="tb-pitfall-when">{pitfall.when}</strong>
                  <p>{pitfall.tip}</p>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="tb-guide-col">
          <div className="tb-guide-block">
            <h3 className="tb-guide-sub">{en ? "Typical Local Prices" : "현지 체감 물가 참고"}</h3>
            <ul className="tb-price-grid">
              {guide.price_anchors.map((anchor) => {
                const converted = formatConvertedRange(anchor.range, fx, lang);
                return (
                  <li key={anchor.item} className="tb-price-card">
                    <span className="tb-price-item">{anchor.item}</span>
                    <strong className="tb-price-range">{anchor.range}</strong>
                    {converted && <span className="tb-price-converted">{converted}</span>}
                  </li>
                );
              })}
            </ul>
          </div>

          <div className="tb-guide-block">
            <h3 className="tb-guide-sub">
              {en ? `${cityName(destination, lang)} Travel FAQ` : `${cityName(destination, lang)} 자주 묻는 질문`}
            </h3>
            <div className="tb-faq-list">
              {guide.faqs.map((faq, idx) => (
                <details
                  key={faq.q}
                  className="tb-faq-item"
                  onToggle={(event) => {
                    if (event.currentTarget.open) trackEvent("faq_toggle", { city: destination.id, index: idx });
                  }}
                >
                  <summary>{faq.q}</summary>
                  <p>{faq.a}</p>
                </details>
              ))}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}

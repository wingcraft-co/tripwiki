import { useState, type FormEvent } from "react";
import type { DestinationDetail, GearItem, TravelPartner, TripBriefingResponse, WeatherSnapshot } from "../types";
import type { Lang } from "../utils/i18n";
import { trackEvent } from "../utils/analytics";

interface Props {
  destination: DestinationDetail;
  pinFit: TripBriefingResponse["pin_fit"];
  electricalFit: TripBriefingResponse["electrical_fit"];
  weather: WeatherSnapshot | null;
  gear: GearItem[];
  partners: TravelPartner[];
  disclosure: string;
  gearDisclosure?: string;
  lang: Lang;
}

interface CheckItem {
  id: string;
  label: string;
  checked: boolean;
}

interface AffiliateOffer {
  id: string;
  title: string;
  description: string;
  priceHint?: string;
  url: string;
  cta: string;
  network: string;
}

const cleanCopy = (text: string) => text.replace(/\s*·\s*/g, ", ");

function weatherSignals(weather: WeatherSnapshot | null) {
  const days = weather?.daily.slice(0, 3) ?? [];
  const maxRain = Math.max(0, ...days.map((day) => day.precip_prob ?? 0));
  const maxUv = Math.max(0, ...days.map((day) => day.uv_max ?? 0));
  return { rainy: maxRain >= 45, highUv: maxUv >= 7 };
}

function buildDefaultChecklist(
  dest: DestinationDetail,
  pinFit: Props["pinFit"],
  electricalFit: Props["electricalFit"],
  weather: WeatherSnapshot | null,
  lang: Lang
): CheckItem[] {
  const en = lang === "en";
  const { rainy, highUv } = weatherSignals(weather);
  const base: CheckItem[] = en
    ? [
        { id: "passport", label: "Check passport validity (6+ months) & entry rules", checked: false },
        { id: "esim", label: "Set up travel eSIM or roaming plan", checked: false },
        { id: "card", label: "No-FX-fee travel card & small local cash", checked: false },
        { id: "insurance", label: "Travel medical & trip insurance", checked: false },
        { id: "entry", label: `Review ${dest.entry_link_label || "entry requirements"}`, checked: false },
      ]
    : [
        { id: "passport", label: "여권 잔여 유효기간과 입국 조건 확인", checked: false },
        { id: "esim", label: "현지 eSIM / 유심 또는 로밍 준비", checked: false },
        { id: "card", label: "트래블카드 충전 & 소액 현지 현금", checked: false },
        { id: "insurance", label: "해외여행자보험 가입 완료", checked: false },
        { id: "entry", label: `${dest.entry_link_label || "입국 서류"} 사전 확인`, checked: false },
      ];
  if (pinFit !== "compatible") {
    base.push({
      id: "adapter",
      label: en
        ? pinFit === "partial"
          ? "Check hotel socket compatibility with your plug"
          : `Pack Type ${dest.plug_types.join("/")} pin adapter`
        : pinFit === "partial"
          ? "숙소 콘센트와 내 플러그 비교"
          : `${dest.plug_types.join("/")} 타입 핀 어댑터 챙기기`,
      checked: false,
    });
  }
  if (electricalFit !== "compatible") {
    base.push({
      id: "voltage",
      label: en
        ? `Verify device input voltage against ${dest.voltage}`
        : `기기 입력 전압, 주파수와 ${dest.voltage} 대조`,
      checked: false,
    });
  }
  if (rainy) {
    base.push({
      id: "umbrella",
      label: en ? "Pack folding umbrella (high rain chance)" : "접이식 우산 챙기기 (예보 강수확률 높음)",
      checked: false,
    });
  }
  if (highUv || dest.gear_tags.includes("sun")) {
    base.push({
      id: "sun",
      label: en ? "Sunscreen & sunglasses" : "자외선 차단제 & 양산/선글라스",
      checked: false,
    });
  }
  if (dest.gear_tags.includes("water_filter")) {
    base.push({
      id: "filter",
      label: en ? "Travel shower filter & stomach medicine" : "여행용 샤워기 필터 & 상비약",
      checked: false,
    });
  }
  if (dest.gear_tags.includes("pickpocket")) {
    base.push({
      id: "strap",
      label: en ? "Phone tether & anti-theft crossbody bag" : "스마트폰 스트랩 & 도난방지 가방",
      checked: false,
    });
  }
  if (dest.gear_tags.includes("long_flight")) {
    base.push({
      id: "flight",
      label: en ? "Neck pillow & digital luggage scale" : "장거리 비행 목베개 & 수하물 저울",
      checked: false,
    });
  }
  base.push({
    id: "powerbank",
    label: en ? "Pack power bank in carry-on luggage" : "보조배터리 기내 수하물로 챙기기",
    checked: false,
  });
  return base;
}

function savedItems(key: string, defaults: CheckItem[]) {
  try {
    const stored = JSON.parse(localStorage.getItem(key) ?? "[]");
    if (!Array.isArray(stored)) return defaults;
    const previous = stored.filter(
      (it): it is CheckItem => it && typeof it.id === "string" && typeof it.label === "string" && typeof it.checked === "boolean"
    );
    return [
      ...defaults.map((item) => ({
        ...item,
        checked: previous.some((old) => old.id === item.id && old.checked),
      })),
      ...previous.filter((item) => item.id.startsWith("custom-")),
    ];
  } catch {
    return defaults;
  }
}

function safeLink(href: string) {
  try {
    return new URL(href).protocol === "https:";
  } catch {
    return false;
  }
}

function offerForItem(
  itemId: string,
  pinFit: Props["pinFit"],
  gear: GearItem[],
  partners: TravelPartner[],
  lang: Lang
): AffiliateOffer | null {
  const en = lang === "en";
  const byPartner = (partnerId: string): AffiliateOffer | null => {
    const found = partners.find((p) => p.id === partnerId && safeLink(p.url));
    if (!found) return null;
    return {
      id: `partner-${found.id}`,
      title: cleanCopy(found.title),
      description: cleanCopy(found.description),
      url: found.url,
      cta: found.cta || (en ? "View offer" : "쿠팡에서 확인"),
      network: found.network || (en ? "travelpayouts" : "coupang"),
    };
  };
  const byGearTag = (tag: string): AffiliateOffer | null => {
    const found = gear.find((g) => safeLink(g.url) && g.tags.includes(tag));
    if (!found) return null;
    return {
      id: found.id,
      title: cleanCopy(found.name),
      description: cleanCopy(found.reason),
      priceHint: found.price_hint ? cleanCopy(found.price_hint) : undefined,
      url: found.url,
      cta: found.network === "amazon" ? "View on Amazon" : en ? "Check item" : "쿠팡에서 확인",
      network: found.network || (en ? "amazon" : "coupang"),
    };
  };

  if (itemId === "passport") return byPartner("passport-case");
  if (itemId === "esim") return byPartner("esim");
  if (itemId === "adapter") return pinFit === "adapter_needed" ? byGearTag("adapter") : null;
  if (itemId === "filter") return byGearTag("water_filter");
  if (itemId === "strap") return byGearTag("pickpocket");
  if (itemId === "umbrella") return byGearTag("umbrella");
  if (itemId === "sun") return byGearTag("sun");
  if (itemId === "flight") return byGearTag("long_flight");
  if (itemId === "powerbank") return byGearTag("powerbank");
  return null;
}

export function PackingSection({
  destination,
  pinFit,
  electricalFit,
  weather,
  gear,
  partners,
  disclosure,
  gearDisclosure,
  lang,
}: Props) {
  const en = lang === "en";
  const key = `wingcraft_trip_checklist_${destination.id}`;
  const defaults = () => buildDefaultChecklist(destination, pinFit, electricalFit, weather, lang);
  const [items, setItems] = useState(() => savedItems(key, defaults()));
  const [chosen, setChosen] = useState<string[]>([]);
  const [text, setText] = useState("");

  const seen = new Set<string>();
  const recs: AffiliateOffer[] = [];
  for (const item of items) {
    if (item.checked || !chosen.includes(item.id)) continue;
    const offer = offerForItem(item.id, pinFit, gear, partners, lang);
    if (!offer || seen.has(offer.id)) continue;
    seen.add(offer.id);
    recs.push(offer);
    if (recs.length >= 2) break;
  }

  const save = (next: CheckItem[]) => {
    setItems(next);
    try {
      localStorage.setItem(key, JSON.stringify(next));
    } catch {
      /* session state remains usable */
    }
  };
  const toggle = (item: CheckItem) => {
    if (!item.checked) setChosen((previous) => previous.filter((id) => id !== item.id));
    trackEvent("checklist_toggle", { city: destination.id, item_id: item.id, checked: !item.checked });
    save(items.map((it) => (it.id === item.id ? { ...it, checked: !it.checked } : it)));
  };
  const toggleRec = (item: CheckItem) => {
    const nextOpen = !chosen.includes(item.id);
    trackEvent("affiliate_rec_toggle", { city: destination.id, item_id: item.id, open: nextOpen });
    setChosen((prev) => (prev.includes(item.id) ? prev.filter((id) => id !== item.id) : [...prev, item.id]));
  };
  const add = (event: FormEvent) => {
    event.preventDefault();
    if (!text.trim()) return;
    save([...items, { id: `custom-${crypto.randomUUID()}`, label: text.trim(), checked: false }]);
    setText("");
  };

  const recDisclosure = en
    ? recs.some((r) => r.network === "amazon")
      ? gearDisclosure || "As an Amazon Associate and Travelpayouts partner, we may earn from qualifying purchases."
      : disclosure || "Affiliate links below: we may earn a commission at no extra cost to you."
    : disclosure || "쿠팡 파트너스 활동의 일환으로, 구매 시 일정액의 수수료를 제공받을 수 있습니다.";

  return (
    <section aria-labelledby="tb-check-heading">
      <div className="tb-inline-between">
        <h2 className="tb-sub" id="tb-check-heading">
          {en ? "Packing Checklist" : "출국 체크리스트"}
        </h2>
        <span className="tb-label">
          {items.filter((it) => it.checked).length}/{items.length} {en ? "packed" : "준비 완료"}
        </span>
      </div>
      <ul className="tb-checklist">
        {items.map((item) => {
          const hasOffer = !item.checked && !!offerForItem(item.id, pinFit, gear, partners, lang);
          const isOpen = chosen.includes(item.id);
          return (
            <li key={item.id}>
              <label>
                <input type="checkbox" checked={item.checked} onChange={() => toggle(item)} />
                <span data-clarity-mask={item.id.startsWith("custom-") ? "true" : undefined}>{item.label}</span>
              </label>
              {hasOffer && (
                <button
                  className="tb-link tb-rec-toggle"
                  type="button"
                  aria-pressed={isOpen}
                  aria-label={
                    en
                      ? `${isOpen ? "Hide" : "Show"} recommendation for ${item.label}`
                      : `${item.label} 추천 ${isOpen ? "숨기기" : "보기"}`
                  }
                  onClick={() => toggleRec(item)}
                >
                  {en ? (isOpen ? "Hide pick" : "See pick") : `추천 ${isOpen ? "숨기기" : "보기"}`}
                </button>
              )}
            </li>
          );
        })}
      </ul>
      {recs.length > 0 && (
        <aside className="tb-soft tb-commerce" aria-label={en ? "Recommended affiliate gear" : "선택한 준비물의 제휴 추천"}>
          <p className="tb-label" data-disclosure>
            {cleanCopy(recDisclosure)}
          </p>
          <ul>
            {recs.map((item) => (
              <li key={item.id}>
                <div className="tb-commerce-head">
                  <h3>{item.title}</h3>
                  {item.priceHint && <span className="tb-price-pill">{item.priceHint}</span>}
                </div>
                <p>{item.description}</p>
                <a
                  href={item.url}
                  className="tb-link"
                  target="_blank"
                  rel="sponsored noopener noreferrer"
                  onClick={() =>
                    trackEvent("affiliate_outbound_click", {
                      city: destination.id,
                      offer_id: item.id,
                      affiliate_network: item.network,
                      lang,
                    })
                  }
                >
                  {item.cta} ↗
                </a>
              </li>
            ))}
          </ul>
        </aside>
      )}
      <form onSubmit={add} className="tb-check-form">
        <label htmlFor="tb-custom-item">{en ? "Add your own item" : "나만의 준비물"}</label>
        <div>
          <input
            id="tb-custom-item"
            className="tb-input"
            data-clarity-mask="true"
            placeholder={en ? "e.g., Sunglasses, medication" : "예: 선글라스"}
            value={text}
            maxLength={100}
            onChange={(event) => setText(event.target.value)}
          />
          <button className="tb-action" type="submit">
            {en ? "Add" : "추가"}
          </button>
        </div>
      </form>
      <button
        type="button"
        className="tb-link tb-reset"
        onClick={() => {
          save(defaults());
          setChosen([]);
        }}
      >
        {en ? "Reset checklist" : "체크리스트 초기화"}
      </button>
    </section>
  );
}

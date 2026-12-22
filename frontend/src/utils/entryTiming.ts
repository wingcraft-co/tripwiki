import type { EntryToolItem } from "../types";
import type { Lang } from "./i18n";

// An arrival date is a civil date, not an instant in the browser's time zone.
// Use UTC for calendar arithmetic so DST never moves a boundary by one day.
const DAY_MS = 86_400_000;
const formatters: Record<Lang, Intl.DateTimeFormat> = {
  ko: new Intl.DateTimeFormat("ko-KR", { timeZone: "UTC", year: "numeric", month: "long", day: "numeric", weekday: "short" }),
  en: new Intl.DateTimeFormat("en-US", { timeZone: "UTC", year: "numeric", month: "short", day: "numeric", weekday: "short" }),
};

export function defaultArrival() {
  const now = new Date();
  return new Date(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate() + 14)).toISOString().slice(0, 10);
}

export function entrySchedule(item: EntryToolItem, arrival: string, lang: Lang = "ko") {
  const en = lang === "en";
  const { timing_mode: mode, window_days: days } = item;
  if (mode === "none") return en ? "No advance filing required" : "별도 사전 신고 불필요";
  if (mode === "optional_before_arrival") {
    return en ? "Optional pre-registration — verify on official portal" : item.timing_label || "사전 등록 여부는 공식 안내를 확인하세요.";
  }
  if (!days || !Number.isInteger(days) || days < 1) {
    return en ? "Check filing window on official portal" : "신청 시점은 공식 안내를 확인하세요.";
  }
  const date = Date.parse(`${arrival}T00:00:00Z`);
  if (!Number.isFinite(date)) return en ? "Enter your local arrival date." : "현지 도착 예정일을 입력하세요.";
  const fmt = formatters[lang];
  if (mode === "window_before_arrival") {
    const prefix = en ? "Filing window" : "접수 가능";
    return `${prefix}: ${fmt.format(date - (days - 1) * DAY_MS)} ~ ${fmt.format(date)}`;
  }
  const prefix = en ? "Recommended apply-by date" : "권장 신청 완료일";
  return `${prefix}: ${fmt.format(date - days * DAY_MS)}`;
}

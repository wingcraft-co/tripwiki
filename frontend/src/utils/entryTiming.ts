import type { EntryToolItem } from "../types";

// An arrival date is a civil date, not an instant in the browser's time zone.
// Use UTC for calendar arithmetic so DST never moves a boundary by one day.
const dayMs = 86_400_000;
const formatter = new Intl.DateTimeFormat("ko-KR", { timeZone: "UTC", year: "numeric", month: "long", day: "numeric", weekday: "short" });
export function defaultArrival() {
  const now = new Date();
  return new Date(Date.UTC(now.getFullYear(), now.getMonth(), now.getDate() + 14)).toISOString().slice(0, 10);
}
export function entrySchedule(item: EntryToolItem, arrival: string) {
  const { timing_mode: mode, window_days: days } = item;
  if (mode === "none") return "별도 사전 신고 불필요";
  if (mode === "optional_before_arrival") return item.timing_label || "사전 등록 여부는 공식 안내를 확인하세요.";
  if (!days || !Number.isInteger(days) || days < 1) return "신청 시점은 공식 안내를 확인하세요.";
  const date = Date.parse(`${arrival}T00:00:00Z`);
  if (!Number.isFinite(date)) return "현지 도착 예정일을 입력하세요.";
  if (mode === "window_before_arrival") return `접수 가능: ${formatter.format(date - (days - 1) * dayMs)} ~ ${formatter.format(date)}`;
  return `권장 신청 완료일: ${formatter.format(date - days * dayMs)}`;
}

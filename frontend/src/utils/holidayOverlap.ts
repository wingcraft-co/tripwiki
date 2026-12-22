// Inputs are ISO calendar dates in the destination, not local instants.
const DAY = 86_400_000;
const utc = (date: string) => Date.parse(`${date}T00:00:00Z`);

export function plusDays(date: string, days: number) {
  const base = utc(date);
  if (!Number.isFinite(base)) return date;
  return new Date(base + days * DAY).toISOString().slice(0, 10);
}

export function overlapDays(start: string, end: string, eventStart: string, eventEnd: string) {
  if (!start || !end || end < start || eventStart > end || eventEnd < start) return 0;
  const from = utc(start > eventStart ? start : eventStart);
  const to = utc(end < eventEnd ? end : eventEnd);
  if (!Number.isFinite(from) || !Number.isFinite(to)) return 0;
  return Math.floor((to - from) / DAY) + 1;
}

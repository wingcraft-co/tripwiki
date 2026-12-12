/** Timezone, weather label, AQI, and outfit recommendation helpers */
import type { Lang } from "./i18n";

export function getOffsetMinutes(timeZone: string, date: Date): number {
  const parts = new Intl.DateTimeFormat("en-US", {
    timeZone,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  }).formatToParts(date);

  const map: Record<string, number> = {};
  for (const p of parts) {
    if (p.type !== "literal") {
      map[p.type] = Number(p.value);
    }
  }
  const hour = map.hour === 24 ? 0 : map.hour;
  const asUtc = Date.UTC(map.year, map.month - 1, map.day, hour, map.minute, map.second);
  const realUtc = Date.UTC(
    date.getUTCFullYear(),
    date.getUTCMonth(),
    date.getUTCDate(),
    date.getUTCHours(),
    date.getUTCMinutes(),
    date.getUTCSeconds()
  );
  return Math.round((asUtc - realUtc) / 60000);
}

export function getTimeDiffHours(originTz: string, destTz: string, now: Date): number {
  const originOffset = getOffsetMinutes(originTz, now);
  const destOffset = getOffsetMinutes(destTz, now);
  return (destOffset - originOffset) / 60;
}

export function formatTimeInZone(timeZone: string, date: Date, lang: Lang = "ko"): {
  time: string;
  seconds: string;
  dateStr: string;
  hour24: number;
  isNight: boolean;
} {
  const timeParts = new Intl.DateTimeFormat("en-US", {
    timeZone,
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  }).formatToParts(date);

  const map: Record<string, string> = {};
  for (const p of timeParts) {
    if (p.type !== "literal") map[p.type] = p.value;
  }
  const h = Number(map.hour === "24" ? "0" : map.hour);
  const dateStr = new Intl.DateTimeFormat(lang === "en" ? "en-US" : "ko-KR", {
    timeZone,
    month: lang === "en" ? "short" : "long",
    day: "numeric",
    weekday: "short",
  }).format(date);

  return {
    time: `${String(h).padStart(2, "0")}:${map.minute}`,
    seconds: map.second,
    dateStr,
    hour24: h,
    isNight: h < 6 || h >= 20,
  };
}

export function formatDiffLabel(diffHours: number, originName: string, lang: Lang = "ko"): string {
  if (Math.abs(diffHours) < 0.01) {
    return lang === "en" ? `Same time as ${originName}` : `${originName}과 시차 없음`;
  }
  const abs = Math.abs(diffHours);
  if (lang === "en") {
    const hourText = Number.isInteger(abs) ? `${abs}h` : `${Math.floor(abs)}h 30m`;
    return diffHours > 0
      ? `${hourText} ahead of ${originName}`
      : `${hourText} behind ${originName}`;
  }
  const hourText = Number.isInteger(abs) ? `${abs}시간` : `${Math.floor(abs)}시간 30분`;
  return diffHours > 0
    ? `${originName}보다 ${hourText} 빠름 (+${abs}h)`
    : `${originName}보다 ${hourText} 느림 (-${abs}h)`;
}

export function formatSyncTimeKst(isoStr: string | null | undefined, lang: Lang = "ko"): string {
  if (!isoStr) return lang === "en" ? "Sync pending" : "동기화 준비 중";
  const d = new Date(isoStr);
  if (Number.isNaN(d.getTime())) return lang === "en" ? "Recently updated" : "최근 갱신";
  if (lang === "en") {
    return new Intl.DateTimeFormat("en-US", {
      timeZone: "UTC",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    }).format(d) + " UTC";
  }
  return new Intl.DateTimeFormat("ko-KR", {
    timeZone: "Asia/Seoul",
    month: "numeric",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  }).format(d) + " KST";
}

export function getWeatherMeta(code: number | null | undefined, lang: Lang = "ko"): {
  label: string;
  emoji: string;
  tone: string;
} {
  const en = lang === "en";
  if (code === null || code === undefined) {
    return { label: en ? "Unavailable" : "정보 없음", emoji: "🌤️", tone: "text-slate-600" };
  }
  if (code === 0) return { label: en ? "Clear" : "맑음", emoji: "☀️", tone: "text-amber-500" };
  if (code === 1) return { label: en ? "Mostly clear" : "대체로 맑음", emoji: "🌤️", tone: "text-amber-500" };
  if (code === 2) return { label: en ? "Partly cloudy" : "구름 조금", emoji: "⛅", tone: "text-sky-500" };
  if (code === 3) return { label: en ? "Overcast" : "흐림", emoji: "☁️", tone: "text-slate-500" };
  if (code === 45 || code === 48) return { label: en ? "Fog" : "안개", emoji: "🌫️", tone: "text-slate-500" };
  if (code >= 51 && code <= 57) return { label: en ? "Drizzle" : "이슬비", emoji: "🌦️", tone: "text-sky-600" };
  if (code >= 61 && code <= 67) return { label: en ? "Rain" : "비", emoji: "🌧️", tone: "text-blue-600" };
  if (code >= 71 && code <= 77) return { label: en ? "Snow" : "눈", emoji: "❄️", tone: "text-cyan-500" };
  if (code >= 80 && code <= 82) return { label: en ? "Showers" : "소나기", emoji: "🌦️", tone: "text-blue-600" };
  if (code >= 85 && code <= 86) return { label: en ? "Snow showers" : "눈보라", emoji: "🌨️", tone: "text-cyan-600" };
  if (code >= 95) return { label: en ? "Thunderstorm" : "뇌우", emoji: "⛈️", tone: "text-indigo-600" };
  return { label: en ? "Cloudy" : "흐림", emoji: "🌤️", tone: "text-slate-600" };
}

export function getAqiMeta(usAqi: number | undefined, lang: Lang = "ko"): {
  label: string;
  badgeClass: string;
} {
  const en = lang === "en";
  if (usAqi === undefined || usAqi === null) {
    return { label: en ? "AQI N/A" : "대기질 측정 중", badgeClass: "bg-slate-100 text-slate-600" };
  }
  const rounded = Math.round(usAqi);
  if (usAqi <= 50) return { label: en ? `AQI Good (${rounded})` : `대기질 좋음 (${rounded})`, badgeClass: "bg-emerald-50 text-emerald-700" };
  if (usAqi <= 100) return { label: en ? `AQI Moderate (${rounded})` : `대기질 보통 (${rounded})`, badgeClass: "bg-sky-50 text-sky-700" };
  if (usAqi <= 150) return { label: en ? `AQI Sensitive (${rounded})` : `민감군 주의 (${rounded})`, badgeClass: "bg-amber-50 text-amber-700" };
  return { label: en ? `AQI Unhealthy (${rounded})` : `대기질 나쁨 (${rounded})`, badgeClass: "bg-rose-50 text-rose-700" };
}

export function getOutfitTip(
  temp: number | undefined,
  minTemp: number | null | undefined,
  maxTemp: number | null | undefined,
  precipProb: number | null | undefined,
  lang: Lang = "ko"
): string {
  const en = lang === "en";
  const tips: string[] = [];
  if (temp !== undefined) {
    if (temp >= 28) tips.push(en ? "Light breathable summer clothes and sunscreen recommended" : "반팔, 린넨 등 통풍 잘되는 여름옷과 선크림 추천");
    else if (temp >= 22) tips.push(en ? "Short sleeves or light shirt plus a thin layer for indoor AC" : "반팔이나 얇은 셔츠, 실내 냉방용 가벼운 겉옷 하나 챙기세요");
    else if (temp >= 16) tips.push(en ? "Long sleeves, light cardigan, or windbreaker works well" : "긴팔 티셔츠나 얇은 가디건, 바람막이가 딱 좋아요");
    else if (temp >= 10) tips.push(en ? "Layered jacket, trench coat, or light sweater recommended" : "트렌치코트, 자켓, 니트 레이어드 추천");
    else if (temp >= 4) tips.push(en ? "Warm coat or packable down jacket and scarf" : "코트나 경량 패딩, 목도리로 보온 챙기세요");
    else tips.push(en ? "Heavy winter parka and warm accessories; watch for ice" : "두꺼운 패딩과 방한용품 필수, 미끄럼 주의");
  }
  if (minTemp != null && maxTemp != null && maxTemp - minTemp >= 10) {
    tips.push(en ? `Wide ${Math.round(maxTemp - minTemp)}°C day-night swing` : `일교차 ${Math.round(maxTemp - minTemp)}°C로 커요`);
  }
  if (precipProb != null && precipProb >= 45) {
    tips.push(en ? `${precipProb}% rain chance, pack a folding umbrella` : `강수확률 ${precipProb}%, 접이식 우산 챙기세요`);
  }
  return tips.join(". ") || (en ? "Pack comfortable layers for local conditions." : "현지 날씨에 맞춰 가볍게 겹쳐 입기 좋은 옷을 추천해요.");
}

export function formatShortWeekday(dateStr: string, lang: Lang = "ko"): { md: string; day: string } {
  const [y, m, d] = dateStr.split("-").map(Number);
  const dt = new Date(Date.UTC(y, m - 1, d));
  const weekdays = lang === "en" ? ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"] : ["일", "월", "화", "수", "목", "금", "토"];
  return {
    md: `${m}/${d}`,
    day: weekdays[dt.getUTCDay()],
  };
}

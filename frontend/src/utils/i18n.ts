/** Language detection, persistence, smart origin inference, and UI helpers (issue #48). */
import type { DestinationCompact, DestinationDetail, OriginCountry } from "../types";

export type Lang = "ko" | "en";

export const STORAGE_LANG_KEY = "wingcraft_trip_lang";

export function detectSystemLang(): Lang {
  if (typeof navigator === "undefined") return "ko";
  const list = Array.isArray(navigator.languages) && navigator.languages.length > 0
    ? navigator.languages
    : [navigator.language || ""];
  const primary = (list.find(Boolean) || "").toLowerCase();
  if (!primary) return "ko";
  return primary.startsWith("ko") ? "ko" : "en";
}

export function readInitialLang(): Lang {
  if (typeof window === "undefined") return "ko";
  try {
    const queryLang = new URLSearchParams(window.location.search).get("lang")?.trim().toLowerCase();
    if (queryLang === "ko" || queryLang === "en") return queryLang;
  } catch {
    // ignore URL parsing errors
  }
  try {
    const stored = localStorage.getItem(STORAGE_LANG_KEY);
    if (stored === "ko" || stored === "en") return stored;
  } catch {
    // ignore storage errors
  }
  return detectSystemLang();
}

export function saveLang(lang: Lang): void {
  try {
    localStorage.setItem(STORAGE_LANG_KEY, lang);
  } catch {
    // ignore storage errors
  }
}

/** Infer default origin country on first visit (when no saved origin exists) from browser timezone & language. */
export function inferDefaultOrigin(lang: Lang): string {
  if (lang === "ko") return "KR";
  try {
    const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || "";
    if (tz === "Asia/Seoul") return "KR";
    if (tz === "Asia/Tokyo") return "JP";
    if (tz === "Asia/Singapore") return "SG";
    if (tz === "Asia/Taipei") return "TW";
    if (tz === "Europe/London") return "GB";
    if (tz.startsWith("Europe/")) return "DE";
    if (tz.startsWith("Australia/")) return "AU";
    if (tz === "America/Vancouver" || tz === "America/Toronto" || tz === "America/Edmonton" || tz === "America/Montreal") {
      return "CA";
    }
    if (
      tz === "America/Los_Angeles" ||
      tz === "America/Denver" ||
      tz === "America/Phoenix" ||
      tz === "America/Anchorage" ||
      tz === "Pacific/Honolulu"
    ) {
      return "US-W";
    }
    if (tz.startsWith("America/")) return "US";
  } catch {
    // fall back to US for English visitors
  }
  return "US";
}

export function originName(origin: OriginCountry, lang: Lang): string {
  return lang === "en" ? origin.name_en : origin.name_ko;
}

export function originCity(origin: OriginCountry, lang: Lang): string {
  return lang === "en" ? origin.city_en || origin.name_en : origin.city_ko;
}

export function cityName(dest: Pick<DestinationCompact | DestinationDetail, "city_name_ko" | "city_name_en">, lang: Lang): string {
  return lang === "en" ? dest.city_name_en : dest.city_name_ko;
}

export function countryName(dest: Pick<DestinationCompact | DestinationDetail, "country_name_ko" | "country_name_en">, lang: Lang): string {
  return lang === "en" ? dest.country_name_en : dest.country_name_ko;
}

export function regionName(dest: Pick<DestinationCompact | DestinationDetail, "region" | "region_en">, lang: Lang): string {
  return lang === "en" ? dest.region_en || dest.region : dest.region;
}

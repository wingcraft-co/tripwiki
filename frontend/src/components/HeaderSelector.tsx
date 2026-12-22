import { useRef, useState } from "react";
import { PanelsTopLeft, Pause, Play, Search, Star, X } from "lucide-react";
import type { DestinationCompact } from "../types";
import { BRAND_TAGLINE, BRAND_TAGLINE_EN } from "../config/brand";
import { cityName, countryName, regionName, type Lang } from "../utils/i18n";
import { HUB_PATHS, cityHref, type FollowLink, type HubId } from "../utils/routes";
import { BrandMark } from "./BrandMark";
import { CountryFlag } from "./CountryFlag";

const HUB_ITEMS: { id: HubId; href: string; ko: string; en: string }[] = [
  { id: "flights", href: HUB_PATHS.flights, ko: "항공권 순위", en: "Flight Deals" },
  { id: "voltage", href: HUB_PATHS.voltage, ko: "전압·어댑터", en: "Voltage & Plugs" },
  { id: "entry", href: HUB_PATHS.entry, ko: "입국·무비자", en: "Entry Rules" },
  { id: "holidays", href: HUB_PATHS.holidays, ko: "현지 연휴", en: "Local Holidays" },
];

interface Props {
  destinations: DestinationCompact[];
  selectedDest: string;
  isBriefing?: boolean;
  activeHub?: HubId | null;
  lang: Lang;
  onChangeLang: (lang: Lang) => void;
  onConfigure: () => void;
  favorites: string[];
  onNavigate: FollowLink;
  onToggleFavorite: (id: string) => void;
}

export function HeaderSelector({
  destinations,
  selectedDest,
  isBriefing = true,
  activeHub = null,
  lang,
  onChangeLang,
  favorites,
  onNavigate,
  onToggleFavorite,
  onConfigure,
}: Props) {
  const en = lang === "en";
  const dialog = useRef<HTMLDialogElement>(null);
  const input = useRef<HTMLInputElement>(null);
  const [query, setQuery] = useState("");
  const [onlyFavorites, setOnlyFavorites] = useState(false);
  const [paused, setPaused] = useState(false);
  const term = query.trim().toLowerCase();
  const results = [...destinations]
    .filter(
      (d) =>
        (!onlyFavorites || favorites.includes(d.id)) &&
        [d.city_name_ko, d.city_name_en, d.country_name_ko, d.country_name_en, d.region, d.region_en || ""].some((name) =>
          name.toLowerCase().includes(term)
        )
    )
    .sort((a, b) => Number(favorites.includes(b.id)) - Number(favorites.includes(a.id)) || Number(b.popular) - Number(a.popular));
  const current = destinations.find((d) => d.id === selectedDest);
  const rank = (d: DestinationCompact) =>
    d.id === selectedDest ? -2 : favorites.includes(d.id) ? favorites.indexOf(d.id) - 1 : d.popular ? 100 : 200;
  const tickerCities = [...destinations].sort((a, b) => rank(a) - rank(b));
  const close = () => dialog.current?.close();
  const open = () => {
    dialog.current?.showModal();
    input.current?.focus();
  };

  const renderTickerChips = (duplicate = false) =>
    tickerCities.map((d) => (
      <a
        key={duplicate ? `dup-${d.id}` : d.id}
        className="tb-chip tb-ticker-chip"
        href={cityHref(d.id)}
        onClick={onNavigate}
        aria-current={!duplicate && d.id === selectedDest ? "page" : undefined}
        tabIndex={duplicate ? -1 : undefined}
      >
        <CountryFlag code={d.country_code} />
        <span className="tb-chip-city">{cityName(d, lang)}</span>
        {typeof d.temp === "number" && Number.isFinite(d.temp) && <span className="tb-chip-temp">{Math.round(d.temp)}°</span>}
      </a>
    ));

  return (
    <>
      <header className="tb-header">
        <div className="tb-wrap tb-header-bar">
          <BrandMark onNavigate={onNavigate} lang={lang} />
          <div className="tb-header-tools">
            {current ? (
              <>
                <button type="button" className="tb-search" aria-haspopup="dialog" onClick={open}>
                  <Search size={17} aria-hidden="true" />
                  <span>{en ? "Cities" : "도시 찾기"}</span>
                </button>
                <button type="button" className="tb-search tb-configure" aria-haspopup="dialog" onClick={onConfigure}>
                  <PanelsTopLeft size={17} aria-hidden="true" />
                  <span>{en ? "Layout" : "화면 구성"}</span>
                </button>
              </>
            ) : (
              <span className="tb-header-tagline">{en ? BRAND_TAGLINE_EN : BRAND_TAGLINE}</span>
            )}
            <div className="tb-lang-toggle" role="group" aria-label={en ? "Language" : "언어 선택"}>
              <button
                type="button"
                aria-pressed={lang === "ko"}
                aria-label="한국어"
                onClick={() => onChangeLang("ko")}
              >
                KO
              </button>
              <button
                type="button"
                aria-pressed={lang === "en"}
                aria-label="English"
                onClick={() => onChangeLang("en")}
              >
                EN
              </button>
            </div>
            <button
              type="button"
              className="tb-lang-btn"
              aria-label={en ? "한국어로 전환" : "Switch to English"}
              onClick={() => onChangeLang(en ? "ko" : "en")}
            >
              {en ? "KO" : "EN"}
            </button>
          </div>
        </div>
        <nav className="tb-hub-bar" aria-label={en ? "Comparison tools" : "비교 허브"}>
          <div className="tb-wrap tb-hub-bar-inner">
            {HUB_ITEMS.map((item) => (
              <a
                key={item.id}
                href={item.href}
                onClick={onNavigate}
                className="tb-hub-link"
                aria-current={activeHub === item.id ? "page" : undefined}
              >
                {en ? item.en : item.ko}
              </a>
            ))}
          </div>
        </nav>
        {current && (
          <dialog
            ref={dialog}
            className="tb-directory"
            aria-labelledby="tb-directory-title"
            onClose={() => {
              setQuery("");
              setOnlyFavorites(false);
            }}
            onClick={(event) => {
              if (event.target === dialog.current) close();
            }}
          >
            <div className="tb-directory-inner">
              <div className="tb-inline-between">
                <h2 id="tb-directory-title">{en ? "Find a Destination" : "여행지 찾기"}</h2>
                <button type="button" className="tb-icon" onClick={close} aria-label={en ? "Close city search" : "도시 검색 닫기"}>
                  <X size={20} />
                </button>
              </div>
              <label className="tb-label" htmlFor="tb-city-search">
                {en ? "City or Country" : "도시 또는 국가"}
              </label>
              <input
                ref={input}
                id="tb-city-search"
                className="tb-input"
                type="search"
                value={query}
                onChange={(event) => setQuery(event.target.value)}
                placeholder={en ? "e.g., Tokyo, London, Seoul, Dubai" : "예: 도쿄, 런던, 두바이"}
              />
              <div className="tb-filter">
                <button type="button" aria-pressed={!onlyFavorites} onClick={() => setOnlyFavorites(false)}>
                  {en ? `All ${destinations.length}` : `전체 ${destinations.length}곳`}
                </button>
                <button type="button" aria-pressed={onlyFavorites} onClick={() => setOnlyFavorites(true)}>
                  {en ? "Favorites" : "즐겨찾기"}
                </button>
              </div>
              {results.length ? (
                <ul className="tb-city-list">
                  {results.map((d) => (
                    <li key={d.id}>
                      <a
                        href={cityHref(d.id)}
                        aria-current={d.id === selectedDest ? "page" : undefined}
                        onClick={(event) => {
                          if (onNavigate(event)) close();
                        }}
                      >
                        <CountryFlag code={d.country_code} size="md" />
                        <strong>{cityName(d, lang)}</strong>
                        <span className="tb-label">
                          {countryName(d, lang)}, {regionName(d, lang)}
                        </span>
                      </a>
                      <button
                        type="button"
                        className="tb-icon"
                        aria-label={en ? `Favorite ${cityName(d, lang)}` : `${cityName(d, lang)} 즐겨찾기`}
                        aria-pressed={favorites.includes(d.id)}
                        onClick={() => onToggleFavorite(d.id)}
                      >
                        <Star size={19} fill={favorites.includes(d.id) ? "currentColor" : "none"} aria-hidden="true" />
                      </button>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="tb-label">{en ? "No matching destinations found." : "조건에 맞는 도시가 없습니다."}</p>
              )}
            </div>
          </dialog>
        )}
      </header>
      {isBriefing && (
        <div className="tb-ticker-bar" data-paused={paused || undefined}>
          <div className="tb-wrap tb-ticker-inner">
            {current ? (
              <>
                <nav className="tb-ticker-viewport" aria-label={en ? "Popular destinations" : "전 세계 주요 여행지 바로가기"}>
                  <div className="tb-ticker-track">
                    <div className="tb-ticker-group">{renderTickerChips(false)}</div>
                    <div className="tb-ticker-group tb-ticker-clone" aria-hidden="true">
                      {renderTickerChips(true)}
                    </div>
                  </div>
                </nav>
                <button
                  type="button"
                  className="tb-ticker-toggle"
                  aria-pressed={paused}
                  aria-label={paused ? (en ? "Resume city ticker" : "도시 롤링 재생") : en ? "Pause city ticker" : "도시 롤링 일시정지"}
                  title={paused ? (en ? "Resume" : "롤링 재생") : en ? "Pause" : "롤링 일시정지"}
                  onClick={() => setPaused((prev) => !prev)}
                >
                  {paused ? <Play size={14} aria-hidden="true" /> : <Pause size={14} aria-hidden="true" />}
                </button>
              </>
            ) : (
              <div className="tb-ticker-placeholder" aria-hidden="true" />
            )}
          </div>
        </div>
      )}
    </>
  );
}

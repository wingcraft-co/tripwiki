import type { BootstrapResponse, TripBriefingResponse } from "../types";
import { cityName, originName, type Lang } from "../utils/i18n";
import { HUB_PATHS, type FollowLink } from "../utils/routes";

interface Props {
  trip: TripBriefingResponse;
  origins: BootstrapResponse["origins"];
  destinations: BootstrapResponse["destinations"];
  passport: string;
  lang: Lang;
  onPassport: (value: string) => void;
  onOrigin: (value: string) => void;
  onDestination: (id: string) => void;
  onFollowLink?: FollowLink;
}

const OFFICIAL_TRAVEL_KO = "https://www.0404.go.kr/ntnSafetyInfo/list";

export function EntryDecision({
  trip,
  origins,
  destinations,
  passport,
  lang,
  onPassport,
  onOrigin,
  onDestination,
  onFollowLink,
}: Props) {
  const en = lang === "en";
  const d = trip.destination;
  const sources = d.entry_requirements.official_sources;
  const primaryUrl = en ? d.entry_link_url : sources[0] ?? d.entry_link_url;
  const effectivePassport = passport || (en ? trip.origin.code.split("-")[0] : "KR");
  const isKoreanScope = !en && (passport === "KR" || passport === "");

  return (
    <section aria-labelledby="tb-entry-heading">
      <h3 className="sr-only" id="tb-entry-heading">
        {en ? "Entry Requirements" : "입국 조건"}
      </h3>
      <div className="tb-conditions">
        <label>
          {en ? "Origin" : "출발지"}
          <select className="tb-field" value={trip.origin.code} onChange={(e) => onOrigin(e.target.value)}>
            {origins.map((o) => (
              <option key={o.code} value={o.code}>
                {originName(o, lang)}
              </option>
            ))}
          </select>
        </label>
        <label>
          {en ? "Destination" : "도착지"}
          <select className="tb-field" value={d.id} onChange={(e) => onDestination(e.target.value)}>
            {destinations.map((city) => (
              <option key={city.id} value={city.id}>
                {cityName(city, lang)}
              </option>
            ))}
          </select>
        </label>
        <label>
          {en ? "Passport" : "여권 발급국"}
          <select className="tb-field" value={en ? effectivePassport : passport} onChange={(e) => onPassport(e.target.value)}>
            {!en && <option value="">대한민국 (기본)</option>}
            <option value="US">{en ? "United States" : "미국"}</option>
            <option value="KR">{en ? "South Korea" : "대한민국"}</option>
            <option value="GB">{en ? "United Kingdom" : "영국"}</option>
            <option value="CA">{en ? "Canada" : "캐나다"}</option>
            <option value="AU">{en ? "Australia" : "호주"}</option>
            <option value="JP">{en ? "Japan" : "일본"}</option>
            <option value="TW">{en ? "Taiwan" : "대만"}</option>
            <option value="OTHER">{en ? "Other country / territory" : "그 밖의 국가/지역"}</option>
          </select>
        </label>
      </div>
      <div className="tb-soft tb-decision">
        {isKoreanScope ? (
          <>
            <p className="tb-state" data-state="eta">
              한국 일반여권 단기 관광 기준
            </p>
            <p className="tb-entry-summary">{d.visa_summary}</p>
            <p className="tb-entry-links">
              <a href={primaryUrl} className="tb-link" target="_blank" rel="noopener noreferrer">
                {d.entry_link_label || "공식 입국 안내"} ↗
              </a>
            </p>
          </>
        ) : en ? (
          <>
            <p className="tb-state" data-state="eta">
              Verify via official immigration portal
            </p>
            <p className="tb-entry-summary">
              Visa, eTA/ESTA, and digital arrival card rules depend on your passport nationality and length of stay. Confirm current requirements directly on {d.country_name_en}'s official portal below.
            </p>
            <p className="tb-entry-links">
              <a href={primaryUrl} className="tb-link" target="_blank" rel="noopener noreferrer">
                {d.entry_link_label || "Official Entry Portal"} ↗
              </a>
            </p>
          </>
        ) : (
          <>
            <p className="tb-state" data-state="unknown">
              직접 확인 필요
            </p>
            <p className="tb-entry-summary">선택한 여권 발급국의 입국 요건은 도착지 정부 또는 대사관 공식 안내를 확인하세요.</p>
            <p className="tb-entry-links">
              <a href={OFFICIAL_TRAVEL_KO} className="tb-link" target="_blank" rel="noopener noreferrer">
                외교부 해외안전여행 ↗
              </a>
            </p>
          </>
        )}
      </div>
      {onFollowLink && (
        <a className="tb-link tb-hub-all" href={HUB_PATHS.entry} onClick={onFollowLink}>
          {en ? "Compare entry portals across 24 destinations →" : "24개국 무비자·전자입국신고서 전체 비교 →"}
        </a>
      )}
    </section>
  );
}

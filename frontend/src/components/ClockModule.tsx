import { useEffect, useState } from "react";
import type { TripBriefingResponse } from "../types";
import { cityName, originCity, type Lang } from "../utils/i18n";
import { formatTimeInZone, getOffsetMinutes } from "../utils/time";
import { TimeOfDayIcon } from "./WeatherIcon";
import { trackEvent } from "../utils/analytics";

const pad = (number: number) => String(number).padStart(2, "0");
const wrapClock = (minutes: number) => ((minutes % 1440) + 1440) % 1440;

export function ClockModule({
  origin,
  destination,
  lang = "ko",
}: Pick<TripBriefingResponse, "origin" | "destination"> & { lang?: Lang }) {
  const en = lang === "en";
  const [now, setNow] = useState(() => new Date());
  const [compare, setCompare] = useState(false);
  useEffect(() => {
    const tick = window.setInterval(() => setNow(new Date()), 1000);
    return () => window.clearInterval(tick);
  }, []);
  const oCity = originCity(origin, lang);
  const dCity = cityName(destination, lang);
  const cities = [
    { name: oCity, zone: origin.timezone },
    { name: dCity, zone: destination.timezone },
  ];
  const clocks = cities.map((city) => {
    try {
      return { ...formatTimeInZone(city.zone, now, lang), offset: getOffsetMinutes(city.zone, now) };
    } catch {
      return null;
    }
  });
  const diff = clocks[0] && clocks[1] ? clocks[1].offset - clocks[0].offset : null;
  const abs = Math.abs(diff ?? 0);
  const hrs = Math.floor(abs / 60);
  const mins = abs % 60;
  const delta =
    diff === null
      ? en
        ? "Time diff unavailable"
        : "시차 확인 불가"
      : diff === 0
        ? en
          ? "No time difference"
          : "시차 없음"
        : en
          ? `${[hrs ? `${hrs}h` : "", mins ? `${mins}m` : ""].filter(Boolean).join(" ")} ${diff > 0 ? "ahead" : "behind"}`
          : `현지가 ${[hrs ? `${hrs}시간` : "", mins ? `${mins}분` : ""].filter(Boolean).join(" ")} ${diff > 0 ? "빠름" : "느림"}`;
  const selected = clocks[0]?.hour24 ?? 0;
  const [hour, setHour] = useState<number | null>(null);
  const referenceHour = hour ?? selected;
  const localMinutes = wrapClock(referenceHour * 60 + (diff ?? 0));
  const localDay = Math.floor((referenceHour * 60 + (diff ?? 0)) / 1440);
  const dayPrefix = en
    ? localDay < 0
      ? "Prev day "
      : localDay > 0
        ? "Next day "
        : ""
    : localDay < 0
      ? "전날 "
      : localDay > 0
        ? "다음 날 "
        : "";
  return (
    <section className="tb-times" aria-labelledby="tb-clock-title">
      <div className="tb-inline-between tb-clock-heading">
        <h2 id="tb-clock-title" className="tb-sub">
          {en ? "World Clock" : "두 도시 시계"}
        </h2>
        <span className="tb-label">{delta}</span>
      </div>
      <dl>
        {cities.map((city, i) => (
          <div className="tb-time-row" key={city.zone + i}>
            <dt>
              {city.name} <small>{clocks[i]?.dateStr ?? (en ? "Date N/A" : "날짜 확인 불가")}</small>
            </dt>
            <dd>
              {clocks[i] ? (
                <>
                  <time dateTime={now.toISOString()}>
                    {clocks[i].time.slice(0, 2)}
                    <span className="tb-colon">:</span>
                    {clocks[i].time.slice(3)}
                  </time>
                  <TimeOfDayIcon hour={clocks[i].hour24} size={22} />
                </>
              ) : (
                "—"
              )}
            </dd>
          </div>
        ))}
      </dl>
      {diff !== null && (
        <details
          className="tb-clock-details"
          onToggle={(event) => {
            const open = event.currentTarget.open;
            setCompare(open);
            trackEvent("clock_compare_toggle", { city: destination.id, open });
          }}
        >
          <summary>{en ? "24-hour comparison" : "24시간 비교"}</summary>
          {compare && (
            <div className="tb-hour-compare">
              <p className="tb-hour-readout">
                <strong>
                  {oCity} {pad(referenceHour)}:00
                </strong>{" "}
                → {dCity} {dayPrefix}
                {pad(Math.floor(localMinutes / 60))}:{pad(localMinutes % 60)}
              </p>
              <input
                type="range"
                min="0"
                max="23"
                step="1"
                value={referenceHour}
                aria-label={en ? `Reference hour in ${oCity}` : `${oCity} 기준 시간`}
                aria-valuetext={en ? `${pad(referenceHour)}:00` : `${referenceHour}시`}
                onChange={(e) => setHour(Number(e.target.value))}
              />
              <div className="tb-hour-scale" aria-hidden="true">
                <span>00</span>
                <span>06</span>
                <span>12</span>
                <span>18</span>
                <span>23</span>
              </div>
            </div>
          )}
        </details>
      )}
    </section>
  );
}

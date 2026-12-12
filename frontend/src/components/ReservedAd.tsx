// Structural reservation only. Load no ad scripts before inventory and consent are integrated.
import type { Lang } from "../utils/i18n";

export function ReservedAd({ client, slot, lang = "ko" }: { client?: string; slot?: string; lang?: Lang }) {
  if (!client?.trim() || !slot?.trim()) return null;
  const label = lang === "en" ? "Advertisement" : "광고";
  return (
    <aside className="tb-ad" aria-label={label}>
      <div className="tb-ad-inner">
        <span className="tb-label">{label}</span>
        <div className="tb-ad-box" aria-hidden="true" />
      </div>
    </aside>
  );
}

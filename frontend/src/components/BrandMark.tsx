import { BRAND_NAME, BRAND_NAME_EN, BRAND_SYMBOL } from "../config/brand";
import type { Lang } from "../utils/i18n";
import type { FollowLink } from "../utils/routes";

export function BrandMark({ onNavigate, lang = "ko" }: { onNavigate: FollowLink; lang?: Lang }) {
  return <a href="/" className="tb-brand-mark" onClick={onNavigate}>
    <img src={BRAND_SYMBOL} width="30" height="30" alt="" /> <span>{lang === "en" ? BRAND_NAME_EN : BRAND_NAME}</span>
  </a>;
}

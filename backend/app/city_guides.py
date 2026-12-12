"""Unified practical travel guides for all 40 destinations (KO and EN)."""
from __future__ import annotations

from .city_guides_asia import ASIA_GUIDES
from .city_guides_en import CITY_GUIDES_EN
from .city_guides_global import GLOBAL_GUIDES

CITY_GUIDES: dict[str, dict] = {**ASIA_GUIDES, **GLOBAL_GUIDES}


def get_city_guide(dest_id: str, lang: str = "ko") -> dict | None:
    if lang == "en":
        return CITY_GUIDES_EN.get(dest_id) or CITY_GUIDES.get(dest_id)
    return CITY_GUIDES.get(dest_id)

"""Who a product is for: men, women, unisex, kids or unknown.

Stores marked `men` or `unisex` in stores.yaml sell only that, so their
products take the store's label. Stores marked `mixed` sell to everyone, so
each product is read for words like "hombre" or "mujer" in its title, type,
tags and any gender option. The website shows `men` and `unisex` only.
"""

import re

from scraper.models import StoreConfig

MEN = re.compile(r"\b(hombres?|caballeros?|men|man|mens|masculin[oa]s?|var[oó]n(es)?)\b", re.IGNORECASE)
WOMEN = re.compile(r"\b(mujer(es)?|damas?|women|woman|womens|femenin[oa]s?)\b", re.IGNORECASE)
KIDS = re.compile(r"\b(niñ[oa]s?|nin[oa]s?|kids?|infantil(es)?|beb[eé]s?|beba|junior)\b", re.IGNORECASE)
UNISEX = re.compile(r"\bunisex\b", re.IGNORECASE)
GENDER_OPTION = re.compile(r"sexo|g[eé]nero|gender", re.IGNORECASE)


def _text(raw: dict) -> str:
    tags = raw.get("tags")
    tags = tags.split(",") if isinstance(tags, str) else (tags or [])
    parts = [str(raw.get("title") or ""), str(raw.get("product_type") or "")]
    parts += [str(t) for t in tags]
    for option in raw.get("options") or []:
        if GENDER_OPTION.search(str(option.get("name", ""))):
            parts += [str(v) for v in option.get("values") or []]
    return " ".join(parts)


def classify(store: StoreConfig, raw: dict) -> str:
    text = _text(raw)
    if KIDS.search(text):
        return "kids"
    if store.audience in ("men", "unisex"):
        return store.audience

    men, women = bool(MEN.search(text)), bool(WOMEN.search(text))
    if UNISEX.search(text) or (men and women):
        return "unisex"
    if men:
        return "men"
    if women:
        return "women"
    # Only the configured men's collections were read, so an unlabelled item is men's.
    return "men" if store.collections else "unknown"

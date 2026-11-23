from __future__ import annotations

import re
from rapidfuzz.fuzz import WRatio

from utils.text_cleaner import clean_text


VOCAL_KEYWORDS = (
    "acapella",
    "a cappella",
    "vocals only",
    "isolated vocals",
    "vocal stem",
    "vocal version",
    "no instrumental",
    "dry vocals",
)


def split_query(query: str) -> tuple[str, str, list[str]]:
    cleaned = re.sub(r"\b(ft\.?|feat\.?|featuring)\b", " featuring ", query, flags=re.I)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    artist = ""
    song = cleaned
    if " - " in cleaned:
        artist, song = cleaned.split(" - ", 1)
    featured = re.findall(r"featuring\s+(.+)$|feat\.?\s+(.+)$|ft\.?\s+(.+)$", cleaned, re.I)
    featured_artists = [part for match in featured for part in match if part]
    return clean_text(artist), clean_text(song), featured_artists


def classify_vocal_status(title: str, description: str) -> str:
    text = clean_text(f"{title} {description}")
    for keyword in VOCAL_KEYWORDS:
        if keyword in text:
            return "Likely vocal-only"
    return "Unverified"


def calculate_match_score(query: str, title: str, description: str) -> int:
    query_clean = clean_text(query)
    title_clean = clean_text(title)
    description_clean = clean_text(description)
    artist, song, featured = split_query(query)

    query_title = song or query_clean
    song_match = WRatio(query_title, title_clean)
    artist_match = WRatio(artist, title_clean) if artist else 0
    vocal_text = f"{title_clean} {description_clean}"
    vocal_match = 100 if any(keyword in vocal_text for keyword in VOCAL_KEYWORDS) else 0
    featured_match = max(
        (WRatio(clean_text(name), title_clean) for name in featured),
        default=0,
    )
    description_match = WRatio(query_clean, description_clean)

    weighted = (
        0.30 * song_match
        + 0.25 * artist_match
        + 0.25 * vocal_match
        + 0.10 * featured_match
        + 0.10 * description_match
    )
    if not artist:
        weighted = 0.55 * song_match + 0.30 * vocal_match + 0.15 * description_match
    return round(max(0, min(100, weighted)))

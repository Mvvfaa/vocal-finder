from __future__ import annotations

import re

VOCAL_TERMS = (
    "acapella",
    "vocals only",
    "isolated vocals",
    "vocal stem",
    "vocal version",
    "no instrumental",
    "dry vocals",
)


def generate_queries(query: str, limit: int = 4) -> list[str]:
    text = re.sub(r"\b(ft\.?|feat\.?|featuring)\b", "", query, flags=re.I)
    text = re.sub(r"[\[\]()]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if not text:
        return []

    lower = text.lower()
    if any(term in lower for term in VOCAL_TERMS):
        return [text][:limit]

    compact = re.sub(r"\s+", " ", text).strip()
    variations = [
        f"{compact} acapella",
        f"{compact} vocals only",
        f"{compact} isolated vocals",
        f"{compact} vocal stem",
    ]
    return variations[:limit]

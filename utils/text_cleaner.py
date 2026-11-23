from __future__ import annotations

import re
import unicodedata


def clean_text(value: str) -> str:
    if not value:
        return ""
    value = unicodedata.normalize("NFKC", value)
    value = re.sub(r"[^\w\s&'-]", " ", value, flags=re.UNICODE)
    return re.sub(r"\s+", " ", value).strip().lower()

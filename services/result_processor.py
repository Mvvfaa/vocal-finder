from __future__ import annotations

from urllib.parse import parse_qs, urlparse

from services.ranking import calculate_match_score, classify_vocal_status
from utils.text_cleaner import clean_text


def normalize_url(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""
    parsed = urlparse(url)
    if "youtube.com" in parsed.netloc and parsed.path == "/watch":
        video_id = parse_qs(parsed.query).get("v", [""])[0]
        return f"https://www.youtube.com/watch?v={video_id}" if video_id else url
    if parsed.netloc in ("youtu.be", "www.youtu.be"):
        video_id = parsed.path.lstrip("/").split("/")[0]
        return f"https://www.youtube.com/watch?v={video_id}" if video_id else url
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}".rstrip("/")


def deduplicate(results: list[dict]) -> list[dict]:
    unique: list[dict] = []
    seen: set[str] = set()
    for result in results:
        url = normalize_url(result.get("url", ""))
        title_key = clean_text(result.get("title", ""))
        key = url or f"title:{title_key}"
        if key in seen:
            continue
        seen.add(key)
        result["url"] = url
        unique.append(result)
    return unique


def process_results(results: list[dict], original_query: str) -> list[dict]:
    normalized = deduplicate(results)
    processed = []
    for result in normalized:
        title = result.get("title") or ""
        description = result.get("description") or ""
        result["match_score"] = calculate_match_score(original_query, title, description)
        result["vocal_status"] = classify_vocal_status(title, description)
        processed.append(result)
    return sorted(processed, key=lambda item: item["match_score"], reverse=True)

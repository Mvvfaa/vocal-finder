from __future__ import annotations

import re
from urllib.parse import parse_qs, urlparse


class YouTubeURLParser:
    def extract_video_id(self, value: str) -> str | None:
        value = value.strip()
        if re.fullmatch(r"[A-Za-z0-9_-]{11}", value):
            return value
        try:
            parsed = urlparse(value)
        except ValueError:
            return None

        if parsed.netloc in ("youtu.be", "www.youtu.be"):
            video_id = parsed.path.lstrip("/").split("/")[0]
        elif "youtube.com" in parsed.netloc:
            if parsed.path == "/watch":
                video_id = parse_qs(parsed.query).get("v", [""])[0]
            elif parsed.path.startswith("/shorts/"):
                video_id = parsed.path.split("/")[2] if len(parsed.path.split("/")) > 2 else ""
            elif parsed.path.startswith("/embed/"):
                video_id = parsed.path.split("/")[2] if len(parsed.path.split("/")) > 2 else ""
            else:
                video_id = ""
        else:
            video_id = ""
        return video_id if re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id) else None

    @staticmethod
    def metadata_to_search_query(metadata: dict) -> str:
        title = metadata.get("title", "").strip()
        if not title:
            return ""
        title = re.sub(
            r"\s*[-|]\s*(official\s*)?(music\s*)?(video|audio|lyric(s)? video).*?$",
            "",
            title,
            flags=re.I,
        )
        title = re.sub(r"\b(official|hd|4k)\b", "", title, flags=re.I)
        title = re.sub(r"\s+", " ", title).strip(" -")
        channel = metadata.get("channel", "").strip()
        if channel and " - topic" in channel.lower():
            channel = channel.rsplit(" -", 1)[0].strip()
        if " - " not in title and channel and channel.lower() not in title.lower():
            return f"{channel} - {title}"
        return title

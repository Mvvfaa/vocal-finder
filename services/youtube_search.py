from __future__ import annotations

import requests


YOUTUBE_API_ROOT = "https://www.googleapis.com/youtube/v3"


class YouTubeSearchError(RuntimeError):
    pass


class YouTubeSearchService:
    def __init__(self, api_key: str, timeout: float = 12.0):
        self.api_key = api_key
        self.timeout = timeout

    def _request(self, endpoint: str, params: dict) -> dict:
        if not self.api_key:
            raise YouTubeSearchError("YouTube API key is not configured.")
        params = {**params, "key": self.api_key}
        try:
            response = requests.get(
                f"{YOUTUBE_API_ROOT}/{endpoint}",
                params=params,
                timeout=self.timeout,
            )
            if response.status_code == 403:
                raise YouTubeSearchError("YouTube quota or access limit reached.")
            response.raise_for_status()
            return response.json()
        except requests.Timeout:
            raise YouTubeSearchError("YouTube request timed out.")
        except requests.RequestException as exc:
            raise YouTubeSearchError(f"YouTube request failed: {exc}") from exc

    def get_video_metadata(self, video_id: str) -> dict:
        data = self._request(
            "videos",
            {"part": "snippet", "id": video_id, "maxResults": 1},
        )
        items = data.get("items", [])
        if not items:
            return {}
        snippet = items[0].get("snippet", {})
        return {
            "title": snippet.get("title", ""),
            "description": snippet.get("description", ""),
            "channel": snippet.get("channelTitle", ""),
            "published_at": snippet.get("publishedAt"),
        }

    def search(self, queries: list[str], max_results: int = 12) -> list[dict]:
        if not queries:
            return []
        primary_query = queries[0]
        data = self._request(
            "search",
            {
                "part": "snippet",
                "q": primary_query,
                "type": "video",
                "maxResults": max_results,
                "safeSearch": "strict",
                "relevanceLanguage": "en",
            },
        )

        results = []
        for item in data.get("items", []):
            video_id = item.get("id", {}).get("videoId")
            if not video_id:
                continue
            snippet = item.get("snippet", {})
            thumbnails = snippet.get("thumbnails", {})
            thumbnail = (
                thumbnails.get("high")
                or thumbnails.get("medium")
                or thumbnails.get("default")
            )
            results.append(
                {
                    "title": snippet.get("title", ""),
                    "description": snippet.get("description", ""),
                    "url": f"https://www.youtube.com/watch?v={video_id}",
                    "source": "YouTube",
                    "thumbnail": thumbnail.get("url") if thumbnail else None,
                    "channel": snippet.get("channelTitle"),
                    "published_at": snippet.get("publishedAt"),
                }
            )
        return results

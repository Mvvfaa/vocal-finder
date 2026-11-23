from __future__ import annotations

from urllib.parse import urlparse

import requests


BRAVE_API_ROOT = "https://api.search.brave.com/res/v1/web/search"


class BraveSearchError(RuntimeError):
    pass


class BraveSearchService:
    def __init__(self, api_key: str, timeout: float = 12.0):
        self.api_key = api_key
        self.timeout = timeout

    def search(self, queries: list[str], max_results: int = 12) -> list[dict]:
        if not self.api_key:
            raise BraveSearchError("Brave API key is not configured.")
        if not queries:
            return []

        headers = {
            "Accept": "application/json",
            "X-Subscription-Token": self.api_key,
        }
        try:
            response = requests.get(
                BRAVE_API_ROOT,
                headers=headers,
                params={"q": queries[0], "count": max_results},
                timeout=self.timeout,
            )
            if response.status_code in (401, 403):
                raise BraveSearchError("Brave API authentication or access limit failed.")
            if response.status_code == 429:
                raise BraveSearchError("Brave API rate limit reached.")
            response.raise_for_status()
            data = response.json()
        except requests.Timeout:
            raise BraveSearchError("Brave Search request timed out.")
        except requests.RequestException as exc:
            raise BraveSearchError(f"Brave Search request failed: {exc}") from exc

        results = []
        web_results = data.get("web", {}).get("results", [])
        for item in web_results[:max_results]:
            url = item.get("url", "")
            domain = urlparse(url).netloc.replace("www.", "") if url else None
            results.append(
                {
                    "title": item.get("title", ""),
                    "description": item.get("description", ""),
                    "url": url,
                    "source": "Web",
                    "thumbnail": None,
                    "channel": None,
                    "domain": domain,
                    "published_at": item.get("age"),
                }
            )
        return results

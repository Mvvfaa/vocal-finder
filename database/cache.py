from __future__ import annotations

import json

from database.db import get_connection


class Cache:
    def __init__(self, database_path: str, ttl_hours: int = 24):
        self.database_path = database_path
        self.ttl_hours = ttl_hours

    def get(self, cache_key: str) -> list[dict] | None:
        with get_connection(self.database_path) as connection:
            row = connection.execute(
                """
                SELECT results_json
                FROM search_cache
                WHERE cache_key = ?
                  AND cached_at >= datetime('now', ?)
                """,
                (cache_key, f"-{self.ttl_hours} hours"),
            ).fetchone()
        if not row:
            return None
        try:
            value = json.loads(row["results_json"])
            return value if isinstance(value, list) else None
        except json.JSONDecodeError:
            return None

    def set(self, cache_key: str, results: list[dict]) -> None:
        with get_connection(self.database_path) as connection:
            connection.execute(
                """
                INSERT INTO search_cache (cache_key, results_json, cached_at)
                VALUES (?, ?, datetime('now'))
                ON CONFLICT(cache_key) DO UPDATE SET
                    results_json = excluded.results_json,
                    cached_at = excluded.cached_at
                """,
                (cache_key, json.dumps(results)),
            )

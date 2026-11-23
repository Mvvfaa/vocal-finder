from __future__ import annotations

from database.db import get_connection


class History:
    def __init__(self, database_path: str):
        self.database_path = database_path

    def add(self, query: str, result_count: int, source: str) -> None:
        with get_connection(self.database_path) as connection:
            connection.execute(
                """
                INSERT INTO search_history (query, result_count, source)
                VALUES (?, ?, ?)
                """,
                (query, result_count, source),
            )

    def get_recent(self, limit: int = 30) -> list[dict]:
        with get_connection(self.database_path) as connection:
            rows = connection.execute(
                """
                SELECT query, searched_at, result_count, source
                FROM search_history
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

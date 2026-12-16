"""A small, read-only helper for checking ShopEasy's database from tests.

Tests READ the database to check what the app wrote. They never write to it:
changing data behind the app's back hides bugs instead of finding them.
"""
import sqlite3
from pathlib import Path


class Db:
    def __init__(self, path: Path):
        # mode=ro: the connection cannot change anything, even by mistake
        self.conn = sqlite3.connect(f"file:{Path(path).as_posix()}?mode=ro", uri=True, timeout=10)
        self.conn.row_factory = sqlite3.Row          # rows behave like dicts: row["email"]

    def all(self, sql: str, params: tuple = ()) -> list[dict]:
        return [dict(row) for row in self.conn.execute(sql, params)]

    def one(self, sql: str, params: tuple = ()) -> dict | None:
        row = self.conn.execute(sql, params).fetchone()
        return dict(row) if row else None

    def scalar(self, sql: str, params: tuple = ()):
        row = self.conn.execute(sql, params).fetchone()
        return row[0] if row else None

    def close(self) -> None:
        self.conn.close()

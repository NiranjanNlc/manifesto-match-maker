from __future__ import annotations

import sqlite3


class DatabaseProvider:
    def __init__(self, db_path: str):
        self._db_path = db_path

    def connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self._db_path)



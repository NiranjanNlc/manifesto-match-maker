from __future__ import annotations

import json
from typing import Any, Mapping

from agentic.db import DatabaseProvider


class LogRepository:
    def __init__(self, db: DatabaseProvider):
        self._db = db

    def log_event(self, event_type: str, session_id: str, payload: Mapping[str, Any]) -> None:
        conn = self._db.connect()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO logs (event_type, session_id, payload) VALUES (?, ?, ?)",
            (event_type, session_id, json.dumps(payload)),
        )
        conn.commit()
        conn.close()



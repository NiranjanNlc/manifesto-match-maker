from __future__ import annotations

from typing import List, Optional, Tuple

from agentic.db import DatabaseProvider


class ManifestoRepository:
    def __init__(self, db: DatabaseProvider):
        self._db = db

    def get_summary(self, party_code: str, category: str) -> Optional[str]:
        conn = self._db.connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT summary FROM manifestos WHERE party_code = ? AND category = ?",
            (party_code, category),
        )
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else None

    def get_summaries_for_party(self, party_code: str) -> List[Tuple[str, str]]:
        conn = self._db.connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT category, summary FROM manifestos WHERE party_code = ?",
            (party_code,),
        )
        rows = cursor.fetchall()
        conn.close()
        return [(r[0], r[1]) for r in rows]

    def get_pair_summaries_by_category(
        self, party_a: str, party_b: str, category: str
    ) -> List[Tuple[str, str]]:
        conn = self._db.connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT party_code, summary FROM manifestos "
            "WHERE party_code IN (?, ?) AND category = ?",
            (party_a, party_b, category),
        )
        rows = cursor.fetchall()
        conn.close()
        return [(r[0], r[1]) for r in rows]



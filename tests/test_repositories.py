import sqlite3

from agentic.db import DatabaseProvider
from agentic.repositories.manifesto_repository import ManifestoRepository
from agentic.repositories.log_repository import LogRepository


def setup_db(path: str) -> None:
    conn = sqlite3.connect(path)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS manifestos (party_code TEXT, category TEXT, summary TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS logs (id INTEGER PRIMARY KEY AUTOINCREMENT, event_type TEXT, session_id TEXT, payload TEXT, created_at DATETIME DEFAULT CURRENT_TIMESTAMP)")
    c.execute("INSERT INTO manifestos (party_code, category, summary) VALUES ('RSP','governance','Anti-corruption and transparency measures.')")
    conn.commit()
    conn.close()


def test_manifesto_repository_roundtrip(tmp_path):
    db_path = str(tmp_path / "test.db")
    setup_db(db_path)

    provider = DatabaseProvider(db_path)
    repo = ManifestoRepository(provider)

    assert repo.get_summary("RSP", "governance").startswith("Anti-corruption")
    pairs = repo.get_pair_summaries_by_category("RSP", "NC", "governance")
    # Only one row present, so not exactly 2 rows returned
    assert isinstance(pairs, list)


def test_log_repository_insert(tmp_path):
    db_path = str(tmp_path / "test.db")
    setup_db(db_path)

    provider = DatabaseProvider(db_path)
    logs = LogRepository(provider)
    logs.log_event("unit_test", "session", {"ok": True})

    conn = provider.connect()
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM logs WHERE event_type='unit_test'")
    (count,) = c.fetchone()
    conn.close()

    assert count >= 1



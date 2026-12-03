"""Tests for modules.carver on databases written by SQLite itself."""
import os
import sqlite3
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modules.carver import carve  # noqa: E402

N = 300


def _make_db(path, secure_delete, delete_ids):
    con = sqlite3.connect(path)
    con.execute("PRAGMA page_size=4096")
    con.execute("PRAGMA auto_vacuum=NONE")
    con.execute(f"PRAGMA secure_delete={'ON' if secure_delete else 'OFF'}")
    con.execute("CREATE TABLE message (_id INTEGER PRIMARY KEY, text_data TEXT, timestamp INTEGER)")
    con.executemany(
        "INSERT INTO message VALUES (?,?,?)",
        [(i, f"MARK{i:04d} scripted test message number {i}", 1700000000000 + i) for i in range(N)],
    )
    con.commit()
    con.executemany("DELETE FROM message WHERE _id=?", [(i,) for i in delete_ids])
    con.commit()
    con.close()


def _markers(records):
    found = set()
    for r in records:
        for v in r.values:
            if isinstance(v, str) and v.startswith("MARK"):
                found.add(int(v[4:8]))
    return found


def test_recovers_deleted_rows_and_invents_nothing(tmp_path):
    db = tmp_path / "msgstore.db"
    deleted = set(range(20, 260))          # frees whole pages and leaves partial pages
    _make_db(db, secure_delete=False, delete_ids=deleted)
    records = carve(str(db))
    found = _markers(records)
    assert found <= set(range(N)), "carver reported a marker that was never written"
    recovered = found & deleted
    # Measured 195/240 on SQLite 3.x / Python 3.13 (AUTOPILOT.md). Floor kept loose because
    # page layout can differ between SQLite builds on CI runners.
    assert len(recovered) >= 0.6 * len(deleted), f"recovered {len(recovered)}/{len(deleted)}"
    assert all(r.status in ("carved-unverified", "carved-partial-header") for r in records)
    assert {r.source for r in records} <= {"freeblock", "unallocated", "freelist"}


def test_recovers_individually_deleted_rows_from_freeblocks(tmp_path):
    # Deleting single rows (the usual WhatsApp case) leaves freeblocks whose first
    # 4 bytes are overwritten; this exercises the header-less decode.
    db = tmp_path / "msgstore.db"
    deleted = set(range(0, N, 3))
    _make_db(db, secure_delete=False, delete_ids=deleted)
    records = carve(str(db))
    found = _markers(records)
    assert found <= set(range(N))
    # Measured 92/100 (AUTOPILOT.md); loose floor for other SQLite builds.
    assert len(found & deleted) >= 0.6 * len(deleted), f"recovered {len(found & deleted)}/{len(deleted)}"
    partial = [r for r in records if r.status == "carved-partial-header"]
    assert partial and all(r.source == "freeblock" and r.values[0] == "<lost>" for r in partial)
    # The surviving columns must decode to exactly what was written.
    for r in partial:
        text = next(v for v in r.values if isinstance(v, str) and v.startswith("MARK"))
        i = int(text[4:8])
        assert text == f"MARK{i:04d} scripted test message number {i}"
        assert r.values[-1] == 1700000000000 + i


def test_failure_control_secure_delete_leaves_nothing(tmp_path):
    # With secure_delete the freed bytes are zeroed, so a correct carver must find no deleted rows.
    db = tmp_path / "msgstore.db"
    deleted = set(range(20, 260))
    _make_db(db, secure_delete=True, delete_ids=deleted)
    assert not (_markers(carve(str(db))) & deleted)


def test_live_db_without_deletions_yields_no_markers(tmp_path):
    db = tmp_path / "msgstore.db"
    _make_db(db, secure_delete=False, delete_ids=[])
    # Live rows sit in allocated cells, which are never scanned.
    assert not _markers(carve(str(db)))


def test_rejects_non_sqlite(tmp_path):
    bad = tmp_path / "x.db"
    bad.write_bytes(b"not a database" * 20)
    with pytest.raises(ValueError):
        carve(str(bad))


def test_does_not_modify_input(tmp_path):
    db = tmp_path / "msgstore.db"
    _make_db(db, secure_delete=False, delete_ids=range(10, 50))
    before = db.read_bytes()
    carve(str(db))
    assert db.read_bytes() == before

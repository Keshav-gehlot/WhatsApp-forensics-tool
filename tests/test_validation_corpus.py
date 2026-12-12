"""Synthetic ground-truth corpus (validation/corpus.py): the pipeline must pass on
a clean corpus and must FAIL, for the reason under test, on planted faults."""
import json
import os
import sqlite3

import pytest

from validation.corpus import SCHEMAS, generate, score_dir

TABLE = {"modern": ("message", "text_data", "timestamp"), "legacy": ("messages", "data", "timestamp")}


def _db(d):
    return os.path.join(d, "msgstore.db")


def _rehash(d):
    """After a planted fault, record the new hash so score_dir runs the scoring
    (the hash check itself is tested separately)."""
    from validation.corpus import _sha256
    p = os.path.join(d, "ground_truth.json")
    meta = json.load(open(p, encoding="utf-8"))
    meta["msgstore_sha256"] = _sha256(_db(d))
    json.dump(meta, open(p, "w", encoding="utf-8"))


@pytest.mark.parametrize("schema", SCHEMAS)
def test_clean_corpus_scores_perfectly(tmp_path, schema):
    generate(str(tmp_path), schema, seed=3, n_msgs=200)
    r = score_dir(str(tmp_path))
    assert (r["exact"], r["partial"], r["false_recoveries"], r["duplicates"]) == (200, 0, 0, 0)
    assert r["recall_exact"] == 1.0 and r["kendall_distance"] == 0.0
    assert r["kendall_tied_pairs"] > 0          # the corpus does contain GT time ties


@pytest.mark.parametrize("schema", SCHEMAS)
def test_generation_is_deterministic(tmp_path, schema):
    a = generate(str(tmp_path / "a"), schema, seed=7, n_msgs=50)
    b = generate(str(tmp_path / "b"), schema, seed=7, n_msgs=50)
    c = generate(str(tmp_path / "c"), schema, seed=8, n_msgs=50)
    assert a["records"] == b["records"] and a["msgstore_sha256"] == b["msgstore_sha256"]
    assert a["records"] != c["records"]


@pytest.mark.parametrize("schema", SCHEMAS)
def test_wrong_time_is_a_partial_match(tmp_path, schema):
    d = str(tmp_path)
    generate(d, schema, seed=3, n_msgs=100)
    table, _, ts = TABLE[schema]
    with sqlite3.connect(_db(d)) as c:
        c.execute(f"UPDATE {table} SET {ts} = {ts} + 5000 WHERE _id = 10")
    _rehash(d)
    r = score_dir(d)
    assert (r["exact"], r["partial"]) == (99, 1)
    assert r["field_accuracy"]["ts"] == pytest.approx(0.99) and r["field_accuracy"]["text"] == 1.0


@pytest.mark.parametrize("schema", SCHEMAS)
def test_missing_row_lowers_recall(tmp_path, schema):
    d = str(tmp_path)
    generate(d, schema, seed=3, n_msgs=100)
    with sqlite3.connect(_db(d)) as c:
        c.execute(f"DELETE FROM {TABLE[schema][0]} WHERE _id = 1")
    _rehash(d)
    r = score_dir(d)
    assert r["exact"] == 99 and r["recall_exact"] == pytest.approx(0.99)


@pytest.mark.parametrize("schema", SCHEMAS)
def test_unmarked_extra_row_is_a_false_recovery(tmp_path, schema):
    d = str(tmp_path)
    generate(d, schema, seed=3, n_msgs=100)
    table, text, _ = TABLE[schema]
    with sqlite3.connect(_db(d)) as c:
        c.execute(f"INSERT INTO {table} (_id, {text}, timestamp) "
                  f"SELECT 9999, 'not in ground truth', timestamp FROM {table} WHERE _id = 1")
        if schema == "modern":
            c.execute("UPDATE message SET chat_row_id = 1, from_me = 0 WHERE _id = 9999")
        else:
            c.execute("UPDATE messages SET key_remote_jid = (SELECT key_remote_jid FROM messages "
                      "WHERE _id = 1), key_from_me = 0 WHERE _id = 9999")
    _rehash(d)
    r = score_dir(d)
    assert r["false_recoveries"] == 1 and r["exact"] == 100


def test_swapped_times_raise_kendall_distance(tmp_path):
    d = str(tmp_path)
    meta = generate(d, "modern", seed=3, n_msgs=100)
    gt = meta["records"]
    # Give the earliest and the latest message each other's time: order and ts both break.
    first, last = gt[0]["text"], gt[-1]["text"]
    with sqlite3.connect(_db(d)) as c:
        t1 = c.execute("SELECT timestamp FROM message WHERE text_data=?", (first,)).fetchone()[0]
        t2 = c.execute("SELECT timestamp FROM message WHERE text_data=?", (last,)).fetchone()[0]
        c.execute("UPDATE message SET timestamp=? WHERE text_data=?", (t2, first))
        c.execute("UPDATE message SET timestamp=? WHERE text_data=?", (t1, last))
    _rehash(d)
    r = score_dir(d)
    assert r["kendall_distance"] > 0 and r["partial"] == 2


def test_changed_database_is_refused(tmp_path):
    d = str(tmp_path)
    generate(d, "modern", seed=3, n_msgs=20)
    with sqlite3.connect(_db(d)) as c:
        c.execute("UPDATE message SET text_data = 'x' WHERE _id = 1")
    with pytest.raises(ValueError, match="does not match"):
        score_dir(d)

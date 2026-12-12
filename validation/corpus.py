"""Synthetic ground-truth corpus for parser validation (paper, Section "Method").

Generates an SQLite msgstore.db in one of the schema layouts that
``modules.db_parser`` supports, plus a sidecar ``ground_truth.json`` that lists
every message with a unique marker, and scores the tool's parse of that
database with ``validation.score``.

What this does and does not test (keep in step with the paper):
- It is for PARSER validation only. A generated database does not reproduce
  WhatsApp's page allocation, WAL/journal or deletion behaviour, so it is never
  used to measure deleted-record recovery.
- The table layouts are the ones the parser assumes ("modern": message/chat/jid;
  "legacy": messages). They are not copied from databases written by real
  WhatsApp builds, so a pass shows the parser agrees with its own schema model,
  not that the model matches a given WhatsApp version.
- Covered: live text messages in one-to-one chats (text, sender, chat, time to
  the second, order). Not yet covered: group sender attribution (the parser's
  Message has no sender field for groups), calls, reactions, edits, media.

Decisions: GT ``ts`` is the message time in whole Unix seconds, truncated
(floor), and the tool's time is truncated the same way. Sender is "me" for
outgoing messages and the chat JID otherwise. The tool's report order is its
timeline order (UTC, stable sort by time), as ``modules.timeline`` builds it.

Usage:
    python -m validation.corpus generate --schema modern --seed 1 --out DIR
    python -m validation.corpus score DIR
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import re
import sqlite3
import sys

from validation.score import score

GENERATOR_VERSION = "1"
SCHEMAS = ("modern", "legacy")
MARKER_RE = re.compile(r"\[GT-\d{5}\]")
BASE_MS = 1_735_689_600_000          # 2025-01-01T00:00:00Z

# Texts chosen to exercise encoding and CSV/formula edge cases. Kept non-sensitive.
BODIES = [
    "see you at the station", "ok 👍", "नमस्ते, कैसे हो?", "line one\nline two",
    'quote "inside" text', "=1+1 should stay text", "", "tab\tseparated",
    "emoji 🎉🎉 and ümlauts", "a" * 300,
]


def _rows(seed: int, n_chats: int, n_msgs: int):
    rng = random.Random(seed)
    chats = [f"91{9000000000 + rng.randrange(10**9)}@s.whatsapp.net" for _ in range(n_chats)]
    t = BASE_MS
    rows = []
    for i in range(n_msgs):
        # Mostly forward in time; some exact repeats and same-second steps make GT ties.
        step = rng.choice([0, 250, 999, 1000, 60_000, 3_600_000])
        t += step
        chat = rng.choice(chats)
        from_me = rng.random() < 0.5
        marker = f"[GT-{i:05d}]"
        body = BODIES[i % len(BODIES)]
        text = f"{marker} {body}".rstrip()
        rows.append({"chat": chat, "from_me": from_me, "text": text, "ms": t, "marker": marker})
    return chats, rows


def generate(out_dir: str, schema: str = "modern", seed: int = 1,
             n_chats: int = 5, n_msgs: int = 400) -> dict:
    if schema not in SCHEMAS:
        raise ValueError(f"schema must be one of {SCHEMAS}")
    os.makedirs(out_dir, exist_ok=True)
    db_path = os.path.join(out_dir, "msgstore.db")
    if os.path.exists(db_path):
        os.remove(db_path)
    chats, rows = _rows(seed, n_chats, n_msgs)
    # Insert in an order that differs from time order, so the tool has to sort.
    order = list(range(len(rows)))
    random.Random(seed + 1).shuffle(order)
    c = sqlite3.connect(db_path)
    if schema == "modern":
        c.executescript("""
        CREATE TABLE jid(_id INTEGER PRIMARY KEY, raw_string TEXT);
        CREATE TABLE chat(_id INTEGER PRIMARY KEY, jid_row_id INT);
        CREATE TABLE message(_id INTEGER PRIMARY KEY, chat_row_id INT, from_me INT,
                             text_data TEXT, timestamp INT, message_type INT);
        """)
        for k, j in enumerate(chats, 1):
            c.execute("INSERT INTO jid VALUES (?,?)", (k, j))
            c.execute("INSERT INTO chat VALUES (?,?)", (k, k))
        chat_id = {j: k for k, j in enumerate(chats, 1)}
        for n, i in enumerate(order, 1):
            r = rows[i]
            c.execute("INSERT INTO message VALUES (?,?,?,?,?,0)",
                      (n, chat_id[r["chat"]], int(r["from_me"]), r["text"], r["ms"]))
    else:
        c.executescript("""
        CREATE TABLE messages(_id INTEGER PRIMARY KEY, key_remote_jid TEXT, key_from_me INT,
                              data TEXT, timestamp INT, media_wa_type INT);
        """)
        for n, i in enumerate(order, 1):
            r = rows[i]
            c.execute("INSERT INTO messages VALUES (?,?,?,?,?,0)",
                      (n, r["chat"], int(r["from_me"]), r["text"], r["ms"]))
    c.commit()
    c.close()
    gt = [{"marker": r["marker"], "text": r["text"], "chat": r["chat"],
           "sender": "me" if r["from_me"] else r["chat"], "ts": r["ms"] // 1000} for r in rows]
    meta = {"generator_version": GENERATOR_VERSION, "schema": schema, "seed": seed,
            "n_chats": n_chats, "n_messages": n_msgs, "sqlite_version": sqlite3.sqlite_version,
            "msgstore_sha256": _sha256(db_path), "records": gt}
    with open(os.path.join(out_dir, "ground_truth.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1, sort_keys=True)
    return meta


def tool_reports(db_path: str) -> list[dict]:
    """The tool's messages as score.py reports, in timeline order."""
    from modules.db_parser import MIN_TS, WaDatabase
    db = WaDatabase(db_path)
    msgs = [m for chat in db.get_chats() for m in chat.messages]
    msgs.sort(key=lambda m: m.timestamp or MIN_TS)   # same stable sort as build_timeline
    out = []
    for m in msgs:
        found = MARKER_RE.search(m.text or "")
        out.append({"marker": found.group(0) if found else None, "text": m.text, "chat": m.chat_jid,
                    "sender": "me" if m.from_me else m.chat_jid,
                    "ts": int(m.timestamp.timestamp()) if m.timestamp else None})
    return out


def score_dir(corpus_dir: str) -> dict:
    with open(os.path.join(corpus_dir, "ground_truth.json"), encoding="utf-8") as f:
        meta = json.load(f)
    db_path = os.path.join(corpus_dir, "msgstore.db")
    if _sha256(db_path) != meta["msgstore_sha256"]:
        raise ValueError("msgstore.db does not match the hash recorded in ground_truth.json")
    result = score(meta["records"], tool_reports(db_path))
    result["schema"] = meta["schema"]
    result["seed"] = meta["seed"]
    return result


def _sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="python -m validation.corpus")
    sub = p.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--schema", choices=SCHEMAS, default="modern")
    g.add_argument("--seed", type=int, default=1)
    g.add_argument("--chats", type=int, default=5)
    g.add_argument("--messages", type=int, default=400)
    g.add_argument("--out", required=True)
    s = sub.add_parser("score")
    s.add_argument("dir")
    a = p.parse_args(argv)
    if a.cmd == "generate":
        meta = generate(a.out, a.schema, a.seed, a.chats, a.messages)
        print(f"wrote {a.out}: {meta['n_messages']} messages, schema {meta['schema']}, "
              f"msgstore sha256 {meta['msgstore_sha256']}")
    else:
        print(json.dumps(score_dir(a.dir), indent=1, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())

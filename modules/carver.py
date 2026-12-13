"""Read-only carving of deleted SQLite records (e.g. from msgstore.db).

Scans the parts of the file that SQLite no longer uses for live rows:
  * freeblocks inside b-tree leaf pages,
  * the unallocated gap between a page's cell-pointer array and its cell area,
  * whole pages on the freelist.
In those regions it looks for byte sequences that decode as a valid SQLite
record (header of serial types followed by the payload).

Every result is a *candidate*: carving cannot prove which table, row or time a
fragment belongs to, so the examiner must corroborate it. Nothing is written to
the input file.

When SQLite frees a cell it overwrites the first 4 bytes with the freeblock
header, destroying the record-header length and the first serial type(s). For
the first record of each freeblock a header-less decode is tried (see
_decode_headless); its leading columns are reported as "<lost>".

If a "-wal" or "-journal" file sits next to the database, every page image in
it is carved too: its cells (older versions of rows) and its free regions. When
a WAL exists, main-file pages that the WAL supersedes are older versions as
well, so their cells are carved. Old page images repeat many rows that still
exist, so each candidate is compared with the database's current rows (read
from a temporary copy) and marked `live_duplicate`; only the unmarked ones are
leads for deleted or changed content.
ponytail: one journal segment, no overflow chains, no freelist pages inside
WAL/journal images; a hot journal is carved but not rolled back.
"""
from __future__ import annotations

import os
import shutil
import sqlite3
import struct
import sys
import tempfile
from dataclasses import dataclass, field

SQLITE_MAGIC = b"SQLite format 3\x00"
JOURNAL_MAGIC = bytes.fromhex("d9d505f920a163d7")
WAL_MAGICS = (0x377F0682, 0x377F0683)
_FIXED = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 6, 6: 8, 7: 8, 8: 0, 9: 0}


@dataclass
class CarvedRecord:
    page: int          # 1-based page number
    offset: int        # byte offset of the record header within the file
    source: str        # "freeblock" | "unallocated" | "freelist" | "superseded-by-wal"
                       # | "{wal,journal}-{cell,free,gap}" (cell = row in an old page image)
    values: list = field(default_factory=list)
    status: str = "carved-unverified"   # or "carved-partial-header"
    live_duplicate: bool | None = None  # True: same values as a current row; None: not checked


def _varint(buf: bytes, i: int, end: int):
    """Decode a SQLite varint at buf[i]. Returns (value, next_index) or None."""
    v = 0
    for n in range(9):
        if i + n >= end:
            return None
        b = buf[i + n]
        if n == 8:
            return (v << 8) | b, i + 9
        v = (v << 7) | (b & 0x7F)
        if b < 0x80:
            return v, i + n + 1
    return None


def _size(st: int):
    if st in _FIXED:
        return _FIXED[st]
    if st in (10, 11):
        return None
    return (st - 12) // 2 if st % 2 == 0 else (st - 13) // 2


def _printable(s: str) -> bool:
    return all(c.isprintable() or c in "\n\r\t" for c in s)


def _decode_record(buf: bytes, i: int, end: int, min_cols: int, min_text: int):
    """Try to decode one record at buf[i:end]. Returns (values, length) or None."""
    r = _varint(buf, i, end)
    if not r:
        return None
    hlen, j = r
    if hlen < 2 or hlen > 512 or i + hlen > end:
        return None
    types = []
    while j < i + hlen:
        r = _varint(buf, j, i + hlen)
        if not r:
            return None
        st, j = r
        if _size(st) is None:
            return None
        types.append(st)
    if j != i + hlen or len(types) < min_cols:
        return None
    r = _decode_body(buf, types, i + hlen, end, min_text)
    return (r[0], r[1] - i) if r else None


def _decode_body(buf: bytes, types: list, p: int, end: int, min_text: int):
    """Decode the payload for serial types starting at buf[p]. Returns (values, end_index)."""
    values, longest = [], 0
    for st in types:
        n = _size(st)
        if p + n > end:
            return None
        raw = buf[p:p + n]
        p += n
        if st == 0:
            values.append(None)
        elif st == 7:
            values.append(struct.unpack(">d", raw)[0])
        elif st in (8, 9):
            values.append(st - 8)
        elif st <= 6:
            values.append(int.from_bytes(raw, "big", signed=True))
        elif st % 2 == 1:
            try:
                s = raw.decode("utf-8")
            except UnicodeDecodeError:
                return None
            if not _printable(s):
                return None
            longest = max(longest, len(s))
            values.append(s)
        else:
            values.append(bytes(raw))
    if longest < min_text:   # ponytail: rejects all-numeric rows to keep false positives down
        return None
    return values, p


def _decode_headless(buf: bytes, i: int, end: int, min_text: int, max_cols: int = 32):
    """Decode a freed cell whose first 4 bytes were overwritten by the freeblock header.

    Those 4 bytes held the payload length, the rowid, the record-header length and
    usually the first serial type(s), so decoding starts part-way through the
    serial-type list. We read c serial types for c = 1..max_cols, treat the body as
    starting right after them, and keep the decoding that ends closest to the end of
    the freeblock. Leading columns are lost; their body bytes are assumed empty
    (NULL, 0/1 constants or a rowid alias), which holds for WhatsApp's INTEGER
    PRIMARY KEY first column.
    ponytail: heuristic; a lost leading column that did hold body bytes shifts the
    decode and it is rejected, not misreported. Schema-guided matching is the upgrade.
    """
    best, types, j = None, [], i
    for _ in range(max_cols):
        r = _varint(buf, j, end)
        if not r or _size(r[0]) is None:
            break
        types.append(r[0])
        j = r[1]
        d = _decode_body(buf, types, j, end, min_text)
        if d and (best is None or end - d[1] < end - best[1]):
            best = d
    return best


def _regions(buf: bytes, page_size: int, n_pages: int):
    """Yield (page, start, end, source) for every region not holding live rows."""
    freelist = set()
    trunk = struct.unpack(">I", buf[32:36])[0]
    seen = set()
    while trunk and trunk <= n_pages and trunk not in seen:
        seen.add(trunk)
        base = (trunk - 1) * page_size
        nxt, count = struct.unpack(">II", buf[base:base + 8])
        count = min(count, (page_size - 8) // 4)
        for k in range(count):
            leaf = struct.unpack(">I", buf[base + 8 + 4 * k:base + 12 + 4 * k])[0]
            if 0 < leaf <= n_pages:
                freelist.add(leaf)
        yield trunk, base + 8 + 4 * count, base + page_size, "freelist"
        trunk = nxt
    for pg in sorted(freelist):
        base = (pg - 1) * page_size
        yield pg, base, base + page_size, "freelist"

    for pg in range(1, n_pages + 1):
        if pg not in freelist and pg not in seen:
            yield from _page_regions(buf, (pg - 1) * page_size, page_size, pg)


def _page_regions(buf: bytes, base: int, page_size: int, pg: int, tag: str = ""):
    """Yield the unallocated gap and freeblocks of the table-leaf page image at buf[base:]."""
    h = base + (100 if pg == 1 else 0)
    if h >= len(buf) or buf[h] != 13:   # only table-leaf pages hold row records
        return
    first_fb, ncells, content = struct.unpack(">HHH", buf[h + 1:h + 7])
    content = content or 65536
    gap_start = h + 8 + 2 * ncells
    if base + content > gap_start:
        yield pg, gap_start, min(base + content, base + page_size), tag or "unallocated"
    fb, hops = first_fb, 0
    while fb and hops < page_size // 4:
        hops += 1
        if fb + 4 > page_size:
            break
        nxt, size = struct.unpack(">HH", buf[base + fb:base + fb + 4])
        if size < 4 or fb + size > page_size:
            break
        yield pg, base + fb + 4, base + fb + size, tag or "freeblock"
        if nxt and nxt <= fb:   # chain must move forward; stop on corruption
            break
        fb = nxt


def _page_cells(buf: bytes, base: int, page_size: int, pg: int):
    """Yield the file offset of each cell's record in a table-leaf page image."""
    h = base + (100 if pg == 1 else 0)
    if h >= len(buf) or buf[h] != 13:
        return
    ncells = struct.unpack(">H", buf[h + 3:h + 5])[0]
    for k in range(min(ncells, page_size // 4)):
        ptr = struct.unpack(">H", buf[h + 8 + 2 * k:h + 10 + 2 * k])[0]
        if not 0 < ptr < page_size:
            continue
        r = _varint(buf, base + ptr, base + page_size)          # payload length
        r = r and _varint(buf, r[1], base + page_size)          # rowid
        if r:
            yield r[1]


def _carve_region(buf, pg, start, end, source, out, min_cols, min_text):
    i = start
    if source == "freeblock" or source.endswith("-free"):
        r = _decode_headless(buf, i, end, min_text)
        if r:
            out.append(CarvedRecord(pg, i, source, ["<lost>"] + r[0], "carved-partial-header"))
            i = r[1]
    while i < end - 2:
        r = _decode_record(buf, i, end, min_cols, min_text)
        if r:
            out.append(CarvedRecord(pg, i, source, r[0]))
            i += r[1]
        else:
            i += 1


def _carve_image(buf, base, page_size, pg, prefix, out, min_cols, min_text):
    """Carve one old page image: its cells and its free regions."""
    for off in _page_cells(buf, base, page_size, pg):
        r = _decode_record(buf, off, base + page_size, min_cols, min_text)
        if r:
            out.append(CarvedRecord(pg, off, f"{prefix}-cell", r[0]))
    for _, start, end, kind in _page_regions(buf, base, page_size, pg):
        _carve_region(buf, pg, start, end, f"{prefix}-{'free' if kind == 'freeblock' else 'gap'}",
                      out, min_cols, min_text)


def _wal_frames(wal: bytes):
    """Yield (page number, image offset, page size) for every frame in a WAL file,
    including frames left over from earlier WAL generations."""
    if len(wal) < 32 or struct.unpack(">I", wal[:4])[0] not in WAL_MAGICS:
        return
    ps = struct.unpack(">I", wal[8:12])[0]
    ps = 65536 if ps == 1 else ps
    if ps < 512 or ps & (ps - 1):
        return
    off = 32
    while off + 24 + ps <= len(wal):
        pg = struct.unpack(">I", wal[off:off + 4])[0]
        if pg:
            yield pg, off + 24, ps
        off += 24 + ps


def _journal_pages(jrn: bytes, page_size: int):
    """Yield (page number, image offset) for the page records of a rollback journal.
    A committed PERSIST journal has its header zeroed, so the header (sector) size
    is then guessed from the first plausible page record."""
    def plausible(off):
        if off + 4 + page_size > len(jrn):
            return False
        pg = struct.unpack(">I", jrn[off:off + 4])[0]
        h = off + 4 + (100 if pg == 1 else 0)
        return 0 < pg < 2 ** 31 and jrn[h] in (2, 5, 10, 13)
    if jrn[:8] == JOURNAL_MAGIC:
        hdrs = [struct.unpack(">I", jrn[20:24])[0]]
    else:
        hdrs = [1 << k for k in range(9, 17)]
    hdr = next((h for h in hdrs if 28 <= h < len(jrn) and plausible(h)), None)
    off = hdr
    while off is not None and plausible(off):
        yield struct.unpack(">I", jrn[off:off + 4])[0], off + 4
        off += 4 + page_size + 4


def _read(path):
    with open(path, "rb") as f:
        return f.read()


def _live_rows(path: str):
    """Current rows of every table, read from a temporary copy of the database
    and its WAL (SQLite may write when it opens a WAL database). None on failure."""
    try:
        with tempfile.TemporaryDirectory() as d:
            copy = os.path.join(d, "live.db")
            shutil.copyfile(path, copy)
            if os.path.exists(path + "-wal"):
                shutil.copyfile(path + "-wal", copy + "-wal")
            con = sqlite3.connect(copy)
            try:
                con.text_factory = lambda b: b.decode("utf-8", "replace")
                names = [r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")]
                return [tuple(row) for n in names
                        for row in con.execute(f'SELECT * FROM "{n.replace(chr(34), chr(34) * 2)}"')]
            finally:
                con.close()
    except (sqlite3.Error, OSError):
        return None


def _mark_live_duplicates(records, rows):
    """Set live_duplicate on each record: True if its values equal a current row.
    NULL in a carved record matches anything (an INTEGER PRIMARY KEY is stored as
    NULL); a partial-header record is compared at every offset past the lost columns."""
    idx = {}
    for row in rows:
        for v in row:
            if isinstance(v, str) and v:
                idx.setdefault(v, []).append(row)
    for rec in records:
        lost = bool(rec.values) and rec.values[0] == "<lost>"
        known = rec.values[1:] if lost else rec.values
        key = max((v for v in known if isinstance(v, str)), key=len, default=None)
        rec.live_duplicate = False
        for row in idx.get(key, ()):
            shifts = range(1, len(row) - len(known) + 1) if lost else range(0, 1 if len(known) <= len(row) else 0)
            if any(all(c is None or c == r for c, r in zip(known, row[m:m + len(known)])) for m in shifts):
                rec.live_duplicate = True
                break


def carve(path: str, min_cols: int = 2, min_text: int = 3) -> list[CarvedRecord]:
    """Carve candidate deleted records from a SQLite database file and its
    -wal / -journal files if present (all read-only)."""
    buf = _read(path)
    if len(buf) < 100 or buf[:16] != SQLITE_MAGIC:
        raise ValueError("not a SQLite 3 database")
    page_size = struct.unpack(">H", buf[16:18])[0]
    page_size = 65536 if page_size == 1 else page_size
    if page_size < 512 or page_size & (page_size - 1):
        raise ValueError(f"invalid page size {page_size}")
    n_pages = len(buf) // page_size
    out = []
    for pg, start, end, source in _regions(buf, page_size, n_pages):
        _carve_region(buf, pg, start, end, source, out, min_cols, min_text)
    if os.path.exists(path + "-wal"):
        wal = _read(path + "-wal")
        frames = list(_wal_frames(wal))
        for pg in sorted({pg for pg, _, _ in frames if pg <= n_pages}):
            base = (pg - 1) * page_size
            for off in _page_cells(buf, base, page_size, pg):
                r = _decode_record(buf, off, base + page_size, min_cols, min_text)
                if r:
                    out.append(CarvedRecord(pg, off, "superseded-by-wal", r[0]))
        for pg, off, ps in frames:
            _carve_image(wal, off, ps, pg, "wal", out, min_cols, min_text)
    if os.path.exists(path + "-journal"):
        jrn = _read(path + "-journal")
        for pg, off in _journal_pages(jrn, page_size):
            _carve_image(jrn, off, page_size, pg, "journal", out, min_cols, min_text)
    rows = _live_rows(path)
    if rows is not None:
        _mark_live_duplicates(out, rows)
    return out


def carve_logged(path: str, log_folder: str, min_cols: int = 2, min_text: int = 3) -> list[CarvedRecord]:
    """Carve `path` and record the run in the custody log of `log_folder`
    (the active case's log takes over when a case is open). The carver only
    reads, so the hash logged after the run is the hash that was carved."""
    from . import custody
    records = carve(path, min_cols, min_text)
    dups = sum(1 for r in records if r.live_duplicate)
    checked = "" if all(r.live_duplicate is not None for r in records) else "; live-row check failed"
    custody.record(log_folder, "carve-deleted-records", path,
                   note=f"{len(records)} candidate record(s), all unverified; "
                        f"{dups} duplicate a live row{checked}")
    for suf in ("-wal", "-journal"):
        if os.path.exists(path + suf):
            custody.record(log_folder, "carve-deleted-records", path + suf, note="carved with " + os.path.basename(path))
    return records


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python -m modules.carver <database.db>")
    for rec in carve(sys.argv[1]):
        dup = " live-duplicate" if rec.live_duplicate else ""
        print(f"page {rec.page} @{rec.offset} [{rec.source}] {rec.status}{dup}: {rec.values}")

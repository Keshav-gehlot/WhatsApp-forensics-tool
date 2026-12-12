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
ponytail: the -wal file is not scanned yet; checkpoint or carve it separately.
"""
from __future__ import annotations

import struct
import sys
from dataclasses import dataclass, field

SQLITE_MAGIC = b"SQLite format 3\x00"
_FIXED = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 6, 6: 8, 7: 8, 8: 0, 9: 0}


@dataclass
class CarvedRecord:
    page: int          # 1-based page number
    offset: int        # byte offset of the record header within the file
    source: str        # "freeblock" | "unallocated" | "freelist"
    values: list = field(default_factory=list)
    status: str = "carved-unverified"   # or "carved-partial-header"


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
        if pg in freelist or pg in seen:
            continue
        base = (pg - 1) * page_size
        h = base + (100 if pg == 1 else 0)
        if buf[h] != 13:          # only table-leaf pages hold row records
            continue
        first_fb, ncells, content = struct.unpack(">HHH", buf[h + 1:h + 7])
        content = content or 65536
        gap_start = h + 8 + 2 * ncells
        if base + content > gap_start:
            yield pg, gap_start, base + content, "unallocated"
        fb, hops = first_fb, 0
        while fb and hops < page_size // 4:
            hops += 1
            nxt, size = struct.unpack(">HH", buf[base + fb:base + fb + 4])
            if size < 4 or fb + size > page_size:
                break
            yield pg, base + fb + 4, base + fb + size, "freeblock"
            if nxt and nxt <= fb:   # chain must move forward; stop on corruption
                break
            fb = nxt


def carve(path: str, min_cols: int = 2, min_text: int = 3) -> list[CarvedRecord]:
    """Carve candidate deleted records from a SQLite database file (read-only)."""
    with open(path, "rb") as f:
        buf = f.read()
    if len(buf) < 100 or buf[:16] != SQLITE_MAGIC:
        raise ValueError("not a SQLite 3 database")
    page_size = struct.unpack(">H", buf[16:18])[0]
    page_size = 65536 if page_size == 1 else page_size
    if page_size < 512 or page_size & (page_size - 1):
        raise ValueError(f"invalid page size {page_size}")
    n_pages = len(buf) // page_size
    out = []
    for pg, start, end, source in _regions(buf, page_size, n_pages):
        i = start
        if source == "freeblock":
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
    return out


def carve_logged(path: str, log_folder: str, min_cols: int = 2, min_text: int = 3) -> list[CarvedRecord]:
    """Carve `path` and record the run in the custody log of `log_folder`
    (the active case's log takes over when a case is open). The carver only
    reads, so the hash logged after the run is the hash that was carved."""
    from . import custody
    records = carve(path, min_cols, min_text)
    custody.record(log_folder, "carve-deleted-records", path,
                   note=f"{len(records)} candidate record(s), all unverified")
    return records


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: python -m modules.carver <database.db>")
    for rec in carve(sys.argv[1]):
        print(f"page {rec.page} @{rec.offset} [{rec.source}] {rec.status}: {rec.values}")

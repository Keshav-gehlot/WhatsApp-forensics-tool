"""
Chain of custody
----------------
Append-only audit log (JSON Lines) plus SHA-256 hashing of every evidence
file the tool pulls, decrypts or exports. One log file per output folder:
`custody_log.jsonl`. Each entry carries a UTC timestamp, the action, the
file's SHA-256 and size, the device serial (if any) and the examiner name.

Entries are chained: each record includes the SHA-256 of the previous
record's line, so deleting or editing an earlier line is detectable with
verify_log(). This is tamper-EVIDENT, not tamper-proof — keep the folder
on write-protected media for real casework.

Examiner signatures (optional): after set_signing_key(), every new record
also carries the examiner's Ed25519 key id and a signature over the record
(including its link to the previous record). The chain alone shows that
earlier lines were not edited; the signatures show which key wrote each
line, so a log rebuilt from scratch by someone without the key fails
verification against the examiner's PUBLIC key. Neither proves the
timestamps are true: the time is the examiner machine's clock.

    python -m modules.custody keygen <prefix>          # <prefix>.key / <prefix>.pub
    python -m modules.custody verify <folder> [--pubkey <prefix>.pub]
"""

import hashlib
import json
import os
import platform
import threading
from datetime import datetime, timezone
from typing import Optional

from Crypto.PublicKey import ECC
from Crypto.Signature import eddsa

LOG_NAME = "custody_log.jsonl"
_lock = threading.Lock()

# Set once from the UI; included in every record.
_log_folder_override: Optional[str] = None   # set by a Case: one log for everything
_examiner = os.environ.get("USERNAME") or os.environ.get("USER") or "unknown"
_case_id = ""
_signing_key = None          # Ed25519 private key (Crypto.PublicKey.ECC), or None


def set_examiner(name: str) -> None:
    global _examiner
    if name and name.strip():
        _examiner = name.strip()


def set_log_folder(folder: Optional[str]) -> None:
    """Send every record to `folder` instead of the folder passed to record().
    Used by case folders so a whole case has a single custody log."""
    global _log_folder_override
    _log_folder_override = folder


def set_case_id(case_id: str) -> None:
    global _case_id
    _case_id = (case_id or "").strip()


def key_id(public_key) -> str:
    """SHA-256 of the raw 32-byte Ed25519 public key: the examiner key id."""
    return hashlib.sha256(public_key.export_key(format="raw")).hexdigest()


def generate_examiner_key(prefix: str, passphrase: Optional[str] = None) -> tuple[str, str]:
    """Write <prefix>.key (PKCS#8 private key, encrypted if a passphrase is
    given) and <prefix>.pub (public key PEM). Returns both paths."""
    key = ECC.generate(curve="Ed25519")
    if passphrase:
        priv = key.export_key(format="PEM", passphrase=passphrase,
                              protection="PBKDF2WithHMAC-SHA512AndAES256-CBC")
    else:
        priv = key.export_key(format="PEM")
    priv_path, pub_path = prefix + ".key", prefix + ".pub"
    fd = os.open(priv_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(priv)
    with open(pub_path, "w") as f:
        f.write(key.public_key().export_key(format="PEM"))
    return priv_path, pub_path


def set_signing_key(path: Optional[str], passphrase: Optional[str] = None) -> Optional[str]:
    """Sign every following record with the Ed25519 key at `path` (None
    stops signing). Returns the key id."""
    global _signing_key
    if path is None:
        _signing_key = None
        return None
    with open(path) as f:
        key = ECC.import_key(f.read(), passphrase=passphrase)
    if not key.has_private() or key.curve != "Ed25519":
        raise ValueError("not an Ed25519 private key")
    _signing_key = key
    return key_id(key.public_key())


def load_public_key(path: str):
    with open(path) as f:
        key = ECC.import_key(f.read())
    if key.curve != "Ed25519":
        raise ValueError("not an Ed25519 public key")
    return key.public_key()


def _signed_bytes(entry: dict) -> bytes:
    body = {k: v for k, v in entry.items() if k != "signature"}
    return json.dumps(body, ensure_ascii=False, sort_keys=True).encode("utf-8")


def sha256_file(path: str, chunk: int = 4 * 1024 * 1024) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _last_line_hash(log_path: str) -> str:
    if not os.path.exists(log_path):
        return "0" * 64
    last = b""
    with open(log_path, "rb") as f:
        for line in f:
            if line.strip():
                last = line.rstrip(b"\r\n")
    return hashlib.sha256(last).hexdigest() if last else "0" * 64


def record(folder: str, action: str, path: Optional[str] = None,
           serial: Optional[str] = None, note: str = "",
           acquisition: Optional[dict] = None) -> dict:
    """Append one record to <folder>/custody_log.jsonl. If `path` is a file
    that exists, its SHA-256 and size are recorded. Never raises on a
    hashing problem — the failure itself is logged — but does raise if
    the log cannot be written, since silent loss of custody data is worse
    than a visible error."""
    folder = _log_folder_override or folder
    os.makedirs(folder, exist_ok=True)
    entry = {
        "time_utc": utc_now(),
        "action": action,
        "examiner": _examiner,
        "case_id": _case_id,
        "host": platform.node(),
        "device_serial": serial or "",
        "file": os.path.abspath(path) if path else "",
        "note": note,
    }
    if path:
        try:
            if os.path.isfile(path):
                entry["sha256"] = sha256_file(path)
                entry["size_bytes"] = os.path.getsize(path)
            else:
                entry["hash_error"] = "path is not a file"
        except OSError as e:
            entry["hash_error"] = str(e)

    if acquisition:
        entry["acquisition"] = acquisition
    key = _signing_key
    if key is not None:
        entry["examiner_key_id"] = key_id(key.public_key())

    log_path = os.path.join(folder, LOG_NAME)
    with _lock:
        entry["prev_record_sha256"] = _last_line_hash(log_path)
        if key is not None:
            entry["signature"] = eddsa.new(key, "rfc8032").sign(_signed_bytes(entry)).hex()
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False, sort_keys=True) + "\n")
    return entry


def record_tree(folder: str, action: str, tree: str, serial: Optional[str] = None,
                acquisition: Optional[dict] = None) -> dict:
    """Hash every file under `tree` into <folder>/<action>_manifest.sha256
    (sha256sum-compatible, relative paths) and log ONE custody record for
    the manifest itself, so a whole pulled Media folder is covered by a
    single verifiable entry."""
    os.makedirs(folder, exist_ok=True)
    manifest = os.path.join(folder, f"{action}_manifest.sha256")
    count = 0
    with open(manifest, "w", encoding="utf-8", newline="\n") as out:
        for root, _dirs, files in os.walk(tree):
            for name in sorted(files):
                full = os.path.join(root, name)
                try:
                    digest = sha256_file(full)
                except OSError as e:
                    out.write(f"# unreadable: {os.path.relpath(full, tree)} ({e})\n")
                    continue
                out.write(f"{digest}  {os.path.relpath(full, tree).replace(os.sep, '/')}\n")
                count += 1
    return record(folder, action, manifest, serial=serial,
                  note=f"{count} files hashed under {os.path.abspath(tree)}",
                  acquisition=acquisition)


def verify_records(folder: str, public_key=None) -> list[str]:
    """Check the whole log and return every problem found (empty = OK).
    Without `public_key` only the hash chain is checked. With it, every
    record must carry a valid signature by that key: unsigned records,
    records signed by another key and bad signatures are all reported."""
    log_path = os.path.join(folder, LOG_NAME)
    if not os.path.exists(log_path):
        return ["no custody log found"]
    problems = []
    want = key_id(public_key) if public_key is not None else None
    verifier = eddsa.new(public_key, "rfc8032") if public_key is not None else None
    prev = "0" * 64
    with open(log_path, "rb") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip(b"\r\n")
            if not line.strip():
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                problems.append(f"record {n}: not valid JSON")
                prev = hashlib.sha256(line).hexdigest()
                continue
            if rec.get("prev_record_sha256") != prev:
                problems.append(f"record {n}: chain broken (previous-record hash does not match)")
            prev = hashlib.sha256(line).hexdigest()
            if want is None:
                continue
            if "signature" not in rec:
                problems.append(f"record {n}: not signed")
            elif rec.get("examiner_key_id") != want:
                problems.append(f"record {n}: signed by another key ({str(rec.get('examiner_key_id'))[:16]}…)")
            else:
                try:
                    verifier.verify(_signed_bytes(rec), bytes.fromhex(rec["signature"]))
                except (ValueError, TypeError):
                    problems.append(f"record {n}: signature does not verify")
    return problems


def verify_log(folder: str, public_key=None) -> tuple[bool, str]:
    """Re-walk the chain (and signatures, if a public key is given).
    Returns (ok, message); the message names the first problem."""
    problems = verify_records(folder, public_key)
    if not problems:
        return True, "chain intact" + (", all records signed by the examiner key" if public_key is not None else "")
    return False, problems[0] + (f" (+{len(problems) - 1} more)" if len(problems) > 1 else "")


def write_case_report(folder: str, title: str = "WhatsApp Forensicator — case report") -> str:
    """Human-readable summary of the custody log, written next to it."""
    folder_for_log = _log_folder_override or folder
    log_path = os.path.join(folder_for_log, LOG_NAME)
    ok, msg = verify_log(folder_for_log)
    lines = [title, "=" * len(title), f"Generated (UTC): {utc_now()}",
             f"Examiner: {_examiner}", f"Case ID: {_case_id or '-'}",
             f"Log integrity: {'OK' if ok else 'PROBLEM'} — {msg}", ""]
    if os.path.exists(log_path):
        with open(log_path, encoding="utf-8") as f:
            for raw in f:
                if not raw.strip():
                    continue
                r = json.loads(raw)
                lines.append(f"[{r['time_utc']}] {r['action']}")
                if r.get("file"):
                    lines.append(f"    file:   {r['file']}")
                if r.get("sha256"):
                    lines.append(f"    sha256: {r['sha256']}  ({r.get('size_bytes', '?')} bytes)")
                if r.get("device_serial"):
                    lines.append(f"    device: {r['device_serial']}")
                if r.get("note"):
                    lines.append(f"    note:   {r['note']}")
    out = os.path.join(folder, "case_report.txt")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return out


def _main(argv=None) -> int:
    import argparse
    import getpass
    ap = argparse.ArgumentParser(prog="python -m modules.custody",
                                 description="Examiner keys and custody-log verification")
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("keygen", help="create <prefix>.key and <prefix>.pub")
    g.add_argument("prefix")
    g.add_argument("--no-passphrase", action="store_true",
                   help="store the private key unencrypted (not recommended)")
    v = sub.add_parser("verify", help="report every break in a custody log")
    v.add_argument("folder")
    v.add_argument("--pubkey", help="examiner public key; every record must be signed by it")
    a = ap.parse_args(argv)
    if a.cmd == "keygen":
        pw = None if a.no_passphrase else getpass.getpass("Passphrase for the private key: ")
        priv, pub = generate_examiner_key(a.prefix, pw or None)
        print(f"private key: {priv}\npublic key:  {pub}\nkey id:      {key_id(load_public_key(pub))}")
        return 0
    pk = load_public_key(a.pubkey) if a.pubkey else None
    problems = verify_records(a.folder, pk)
    for p in problems:
        print("BREAK:", p)
    if problems:
        return 1
    print("OK: chain intact" + (f", every record signed by key {key_id(pk)[:16]}…" if pk else
                              " (signatures not checked: no --pubkey)"))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())

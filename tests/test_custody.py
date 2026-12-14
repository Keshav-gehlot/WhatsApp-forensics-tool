"""Examiner signatures, acquisition metadata and break reporting in the custody log."""
import hashlib
import json

import pytest

from modules import custody


@pytest.fixture(autouse=True)
def _no_key():
    custody.set_signing_key(None)
    yield
    custody.set_signing_key(None)


@pytest.fixture
def keys(tmp_path):
    priv, pub = custody.generate_examiner_key(str(tmp_path / "examiner"), "pw")
    return priv, custody.load_public_key(pub)


def _lines(folder):
    return (folder / custody.LOG_NAME).read_text().splitlines()


def _rewrite_rechained(folder, edit):
    """What someone WITHOUT the examiner key can do: edit records, then
    rebuild every prev_record_sha256 so the hash chain is intact again."""
    recs = [json.loads(line) for line in _lines(folder)]
    edit(recs)
    prev, out = "0" * 64, []
    for r in recs:
        r["prev_record_sha256"] = prev
        line = json.dumps(r, ensure_ascii=False, sort_keys=True)
        out.append(line)
        prev = hashlib.sha256(line.encode()).hexdigest()
    (folder / custody.LOG_NAME).write_text("\n".join(out) + "\n")


def _signed_log(tmp_path, keys):
    priv, _pub = keys
    custody.set_signing_key(priv, "pw")
    ev = tmp_path / "msgstore.db"
    ev.write_bytes(b"evidence")
    custody.record(str(tmp_path), "adb-pull-msgstore", str(ev), serial="SER1",
                   acquisition={"method": "adb root / su pull", "device_model": "Pixel"})
    custody.record(str(tmp_path), "decrypt", None, note="crypt15")
    custody.record(str(tmp_path), "export", None, note="xlsx")
    return tmp_path


def test_signed_log_verifies_with_examiner_key(tmp_path, keys):
    folder = _signed_log(tmp_path, keys)
    assert custody.verify_records(str(folder), keys[1]) == []
    rec = json.loads(_lines(folder)[0])
    assert rec["examiner_key_id"] == custody.key_id(keys[1])
    assert rec["acquisition"]["device_model"] == "Pixel"


def test_rechained_forgery_passes_chain_but_fails_signatures(tmp_path, keys):
    folder = _signed_log(tmp_path, keys)
    _rewrite_rechained(folder, lambda recs: recs[1].update(note="crypt14"))
    assert custody.verify_records(str(folder)) == []           # chain alone is fooled
    # the signature covers the link to the previous record, so re-chaining
    # also invalidates every later record's signature
    assert custody.verify_records(str(folder), keys[1]) == ["record 2: signature does not verify",
                                                            "record 3: signature does not verify"]


def test_acquisition_metadata_is_covered_by_signature(tmp_path, keys):
    folder = _signed_log(tmp_path, keys)
    _rewrite_rechained(folder, lambda recs: recs[0]["acquisition"].update(device_model="Galaxy"))
    assert custody.verify_records(str(folder), keys[1]) == [
        f"record {n}: signature does not verify" for n in (1, 2, 3)]


def test_every_break_is_reported_not_just_the_first(tmp_path, keys):
    folder = _signed_log(tmp_path, keys)
    lines = _lines(folder)
    lines[0] = lines[0].replace("adb-pull-msgstore", "adb-pull-other")   # breaks chain at 2, sig at 1
    lines[2] = lines[2].replace("xlsx", "txt")                           # sig at 3
    (folder / custody.LOG_NAME).write_text("\n".join(lines) + "\n")
    problems = custody.verify_records(str(folder), keys[1])
    assert problems == ["record 1: signature does not verify",
                        "record 2: chain broken (previous-record hash does not match)",
                        "record 3: signature does not verify"]
    ok, msg = custody.verify_log(str(folder), keys[1])
    assert not ok and msg.endswith("(+2 more)")


def test_unsigned_and_foreign_key_records_are_reported(tmp_path, keys):
    custody.record(str(tmp_path), "case-opened", None)                  # before a key was loaded
    _signed_log(tmp_path, keys)
    other, _ = custody.generate_examiner_key(str(tmp_path / "other"))
    custody.set_signing_key(other)
    custody.record(str(tmp_path), "export", None)
    problems = custody.verify_records(str(tmp_path), keys[1])
    assert problems[0] == "record 1: not signed"
    assert problems[1].startswith("record 5: signed by another key")
    assert len(problems) == 2


def test_wrong_passphrase_and_public_key_as_signing_key_are_refused(tmp_path, keys):
    priv, _pub = keys
    with pytest.raises(ValueError):
        custody.set_signing_key(priv, "wrong")
    with pytest.raises(ValueError):
        custody.set_signing_key(str(tmp_path / "examiner.pub"))


def test_cli_verify_exit_codes(tmp_path, keys, capsys):
    folder = _signed_log(tmp_path, keys)
    pub = str(tmp_path / "examiner.pub")
    assert custody._main(["verify", str(folder), "--pubkey", pub]) == 0
    _rewrite_rechained(folder, lambda recs: recs[2].update(note="pdf"))
    assert custody._main(["verify", str(folder)]) == 0
    assert custody._main(["verify", str(folder), "--pubkey", pub]) == 1
    assert "BREAK: record 3: signature does not verify" in capsys.readouterr().out


def test_case_verify_lists_signature_breaks(tmp_path, keys):
    from modules.case import Case
    case = Case.create(str(tmp_path / "case"), case_id="C1", examiner="K")
    case.activate()
    custody.set_signing_key(keys[0], "pw")
    custody.record(case.custody_dir, "decrypt", None)
    ok, msg = case.verify(keys[1])
    assert not ok and "record 1: not signed" in msg       # case-opened came before the key
    assert "record 2" not in msg


def test_acquisition_metadata_records_failures_instead_of_guessing(monkeypatch):
    from modules import adb_extractor

    def boom(*a, **k):
        raise adb_extractor.AdbError("device offline")
    monkeypatch.setattr(adb_extractor, "_run", boom)
    meta = adb_extractor.acquisition_metadata("SER1", "adb backup (non-root)")
    assert meta["method"] == "adb backup (non-root)" and meta["device_serial"] == "SER1"
    assert "device offline" in meta["device_info_error"] and "device_model" not in meta
    assert "adb_version_error" in meta

# AUTOPILOT — WhatsApp Forensicator
## Queue
- Target venue: IEEE Access (Q1/Q2 to confirm; rolling; IEEE Access LaTeX template; under 20 pages recommended; single-anonymized, bios for all authors)
- Readiness: draft
- [x] 1. Deleted-message carving core: read-only carver for freelist pages, freeblocks and unallocated page space, with header-less decode for freed cells, CLI and tests
- [ ] 2. Carving in the app: a "Deleted Messages (carved)" tab or section that runs the carver on the case's decrypted msgstore.db, labels every row as a candidate, logs the run in the custody log and exports results (TXT/XLSX)
- [ ] 3. Carve the -wal file and rollback journal as well as the main database, and mark candidates that duplicate a live row
- [ ] 4. Confirmed chain of custody: sign each custody-log entry with an examiner key, record examiner identity and acquisition metadata, and add a verify command that reports any break
- [ ] 5. Timeline reconstruction: merge carved candidates into the UTC timeline as a separate, clearly marked layer
- [ ] 6. Tests for large and interrupted backups: streaming decryption of a multi-GB synthetic backup, truncated files and interrupted adb pulls fail cleanly and are logged as inconclusive
- [ ] 7. Windows installer (Inno Setup, bundling adb) built by the release workflow and attached to GitHub Releases
- [x] 10. Validation scoring: the paper's matching rules and metrics (exact/partial, duplicates, false recoveries, field accuracy, Kendall distance, inconclusive coverage, Wilson and cluster-bootstrap intervals) as validation/score.py with hand-computed tests
- [ ] 11. Synthetic ground-truth corpus generator per WhatsApp schema version (parser validation only, as the paper says), with a sidecar ground-truth file and a script that scores the tool's output with validation/score.py
- [ ] 12. BLOCKED: needs Keshav – ieeeaccess.cls is not available in the build environment (IEEE distributes it outside CTAN) — commit the official IEEE Access template to docs/paper/ so the paper can move to it
- [ ] 8. BLOCKED: needs Keshav – real-device and consented-backup testing needs physical phones and ethics committee approval — measure carving recall on databases written by the real WhatsApp app
- [ ] 9. BLOCKED: needs Keshav – code-signing certificate for the Windows installer — sign the installer in CI

## Run log
- 2026-12-07 (IST) · research · validation/score.py: executable form of the paper's matching rules, metrics and intervals; 8 hand-computed tests (mutation checks: 5 of 6 caught, the survivor is equivalent because tied pairs are excluded first); paper Metrics cites it; builds 4/4 pages · 5fea3c0 (main) · tests: pass (31 pytest; new files pyflakes-clean) · skills: engineering:testing-strategy, research-integrity:research-integrity · next: 11 · blockers: Access template file, consented-backup validation (ethics), installer signing
- 2026-12-04 (IST) · app · Added modules/carver.py: read-only carving of deleted SQLite records from freelist pages, freeblocks and unallocated space, with a header-less decode for freed cells whose first 4 bytes are overwritten; CLI `python -m modules.carver`; 6 new tests incl. a secure_delete failure control and an input-unchanged check; mutation checks (broken varint, disabled region walk, disabled header-less decode) each made a test fail. Measured on SQLite-generated fixtures (Python 3.13): 195/240 bulk-deleted rows and 92/100 singly deleted rows recovered; real WhatsApp recall not measured. GUI smoke tests not run locally (no tkinter in this container); CI runs them · 4425ca5 (main) · tests: pass (23 pytest, pyflakes clean) · skills: anthropic-skills:ponytail, engineering:testing-strategy · next: 2. Carving in the app · blockers: real-device/consented-backup measurement (ethics approval), installer code-signing certificate

# WhatsApp Forensicator – novelty position (4 Dec 2026)

Status: **candidate claim, not a proven novelty.** A search can show that something *was* done; it can never show that nothing was. This claim has to survive full-text reading of the closest work and an adversarial internal review before it goes into the paper. Written 4 Dec 2026 after targeted searches (OpenAlex title search + web); not a systematic review.

## Not novel (cite, don't claim)
- **Decrypting crypt12, crypt14 and crypt15.** The open-source *wa-crypt-tools* (ElDavoo, 2022–, citable) and other public tools already do this. Prabowo et al. (2025) show crypt14 key extraction and decryption. Sahya, Cahyani & Prayudi (ICoSEIT 2026) evaluate a structured WhatsApp-decryption workflow.
- **Parsing msgstore.db artefacts:** Anglano 2014; Walnycky et al. 2015; Sudiana et al. 2024 (disappearing messages).
- **"Supports crypt15" is a feature, not a contribution.**
- **Hash-chained, examiner-signed custody logs** (added 15 Dec 2026): standard evidence-handling practice (chain of custody, Elgohary et al. 2022; Ed25519, RFC 8032). The tool has one; the paper does not claim it.

## Candidate novelty: measured reliability of WhatsApp deleted-message recovery
**Claim.** Tools and papers recover deleted messages and rebuild timelines, but none was found that **measures how often the recovered content is right**. That means:
- precision and recall of carved messages;
- timeline-ordering errors;
- false recoveries;
- across WhatsApp schema versions and backup formats.

The measurement uses a **synthetic ground-truth corpus**, in the spirit of tool-validation programmes like NIST CFTT and Nemetz et al.'s SQLite corpus. Every result carries a **chain-of-custody record** and an explicit **inconclusive** outcome instead of a guess.

**Why this is more than integration:**
- The contribution is the validation method, the corpus and the measured error rates. This is what courts and reviewers ask of forensic tools (Daubert-style known error rate).
- The tool is the vehicle, not the claim.

## Must address before claiming
- Read Prabowo et al. 2025, Sudiana et al. 2024, Sahya et al. 2026 and the 2025 ResearchGate "WhatsApp deleted message forensics framework" item. The last one is not peer reviewed; check what it measures.
- Baseline: run at least one existing open tool on the same corpus and compare error rates.
- Validation on real backups is still blocked on Keshav. The synthetic results must not be presented as final.

## Searches (4 Dec 2026)
- **OpenAlex:** WhatsApp crypt15 forensic decryption.
- **Web:** crypt15 decrypt tools, deleted-message forensics validation.

## Searches (13 Dec 2026)
- **OpenAlex** (works from 2021, titles and abstracts only; nothing read in full): "WhatsApp forensic recovery accuracy ground truth"; "WhatsApp deleted message recovery evaluation"; "SQLite forensic tool validation corpus".
- Blocked or not searched: Google Scholar, IEEE Xplore, ACM DL (not reachable from the build environment).
- **Threatens part of the claim (abstract only):** Bulla 2026, *Failure Transparency in Android Forensic Parsing Under Schema and Representation Drift: A Controlled ALEAPP Microbenchmark*, Research Square preprint, doi:10.21203/rs.3.rs-10927741/v1. It builds synthetic SQLite databases with known ground truth for ALEAPP's WhatsApp contacts and one-to-one messages, applies five schema-drift conditions, and measures missed and misread artefacts and whether the parser warns the examiner (it proposes a "forensic guard"). So (a) synthetic ground-truth validation of a WhatsApp message parser is not new, and (b) the fallback claim's "inconclusive instead of a guess" design overlaps with its failure-transparency guard. It does not measure deleted-message recovery, so the kill criterion is not met.
- **Narrows the carving side (abstract only):** Pawlaszczyk 2026, *Recovering Deleted and Manipulated Records from SQLite Databases: A Reproducible Benchmark of SQLite Forensic Tools*, ScienceOpen preprint, doi:10.14293/pr2199.004813.v1. Eight SQLite recovery tools scored on the Nemetz corpus v2.0 with one scorer. Generic SQLite, not WhatsApp; benchmarking generic SQLite carving is not new.
- Also seen: Khatiwala et al. 2026 (arXiv 2611.03323), LLM-based evidence extraction from mobile SQLite against examiner-verified ground truth; not recovery of deleted WhatsApp messages.
- **Effect on the claim:** the main claim (measured accuracy of WhatsApp deleted-message recovery on databases written by the real app) is unchanged but must be stated against these two works; the fallback in the kill criterion ("custody/inconclusive design") is weaker and needs a sharper difference from Bulla 2026. Both must be read in full (AUTOPILOT task 14). This search is not a systematic review and does not establish novelty.

## Full-text reading of the two closest works (14 Dec 2026, AUTOPILOT task 14)
Both read in full (CC BY 4.0 PDFs from the preprint servers); metadata checked on Crossref and OpenAlex, no retraction or update notice. Both are preprints, not peer reviewed. This is this team's reading, not the independent audit.

**Bulla 2026** (Research Square, posted 7 Sep 2026, single author, Oregon Institute of Technology).
- What it does: ALEAPP (one pinned commit) on two WhatsApp artefacts, contacts (`wa.db`) and one-to-one messages (`msgstore.db` + `wa.db`), 20 synthetic records each. Five constructed drift conditions (added column, renamed column, renamed table, relationship moved to a new column for 5 of 20 messages, 5 timestamps changed from ms to s) plus a valid-empty control; one run per condition.
- Results: 45 false negatives over three conditions, 5 timestamp errors in one, no false positives; ALEAPP gave a meaningful warning in 0/4 materially wrong conditions; a pre-parse "forensic guard" (required tables/columns, join survival count, timestamp magnitude) flagged 4/4 and passed the controls. The guard was built after the failures were known and evaluated on the same conditions (the author says so).
- Explicitly out of scope: WAL files, deleted records, real app migrations, corruption, encryption. Also no real-app databases, no ordering metric, no intervals.
- Overlap with us: (a) synthetic ground-truth validation of a WhatsApp parser, with artefact recall kept apart from field correctness; (b) the "inconclusive instead of a guess" idea, as examiner-visible failure transparency. Both are now credited in the paper and not claimed as new.
- Difference that remains: deleted-message recovery; databases written by the real app; per app version and backup format; inconclusive counted inside the accuracy metrics (coverage, conditional and unconditional accuracy) rather than raised as a separate warning; ordering error and intervals.

**Pawlaszczyk 2026** (ScienceOpen Preprints, posted 16 Nov 2026, single author, Hochschule Mittweida; author develops FQLite, disclosed).
- What it does: eight open SQLite recovery tools (FQLite, sqlite4n6, SQLite Dissect, bring2lite, SQLite GUI Analyzer, NFI xsqlite, sqlite_extract, `.recover`) through thin adapters and one scorer, on 91 Nemetz corpus v2.0 databases (categories 0A–0E and 11–19), three Lee et al. (2025) false-positive scenarios and two self-generated NIST CFTT SFT-03 databases (rollback journal and WAL); harness and data on Zenodo (doi:10.5281/zenodo.23928446, not opened).
- Results: deleted-record recall 0.051–0.991, precision 0.084–1.000 (FQLite 0.991/1.000); on SFT-03, four tools report 24–1,897 current rows as deleted, and only FQLite labels old versions (UPDATE) apart from deleted rows (DELETE). Recall identifies a record by its 2nd and 3rd columns, not the full row (the author flags this).
- Note: the ScienceOpen abstract page says "94 databases including all nine anti-forensic categories"; the PDF says 91 Nemetz databases plus 3 Lee + 2 SFT-03 = 96. The PDF is what was read.
- Overlap with us: benchmarking generic SQLite carving against ground truth is done, with a public harness; its region list (freeblocks, unallocated, freelist, WAL, journal) and false-claim class match our carver's design and task 3.
- Difference that remains: no messaging-app databases, no WhatsApp schema, no field-level accuracy of message fields, no app-version or backup-format dimension.
- Use for us: its harness and tools (e.g. FQLite or sqlite4n6) are candidate comparators for RQ4 (Keshav to decide), and SFT-03 is a ready test for task 3 (WAL/journal carving and live-duplicate flagging).

**Effect on the claim (14 Dec 2026).** Kill criterion not met: neither reports measured accuracy of WhatsApp deleted-message recovery. The main claim stands but is narrowed in the paper to "measured, field-level accuracy of deleted WhatsApp message recovery on databases written by the real app, per app version and backup format". The fallback named in the kill criterion is weaker than written: the inconclusive design overlaps with Bulla's guard, so the paper now credits it and says the fallback (method, executable scoring, tool) is weaker. Whether that fallback is still publishable at IEEE Access is Keshav's call. The main claim depends entirely on the real-app measurement (task 8, blocked on ethics approval). Novelty is not validated by this reading.

**Leads cited by these two works, not yet read (verify before citing):** Lee et al. 2025, FSI:DI 55:302031 (SQLite deleted-record recovery survey, false positives); Claij-Swart et al. 2025, FSI:DI 54:301985 (reference data after app updates; reports a WhatsApp migration that broke message extraction and a 1969 timestamp); Azahari et al. 2026, FSI:DI 56:302059 (schema drift across 320 Android app versions); Wickramasekara et al. 2026, FSI:DI 56:302055 (AutoDFBench); Hargreaves et al. 2024, FSI:DI 48:301679 (error model for forensic tools); NIST CFTT SQLite Data Recovery Specification v1.0 (2021).

## Searches (15 Dec 2026, research run)
OpenAlex only (Google Scholar, IEEE Xplore and ACM DL not reachable from the build environment), publications from 1 Jun 2025:
- "WhatsApp deleted message recovery validation error rate"
- "SQLite deleted record carving WhatsApp ground truth"
- "signed chain of custody log mobile forensic tool"

Relevant hits (abstract only, read via OpenAlex; not read in full):
- Doğanay and Bülbül, "Forensic Reconstruction and Recall-Event Assessment of Unsupported iOS Messaging Artifacts: A Turkcell BiP …", IEEE Access 2026, doi 10.1109/ACCESS.2026.3737731. A parser for BiP on iOS, controlled datasets with delete-for-everyone and delete-for-me scenarios. Different app and platform, and the abstract reports artifact identification, not measured recovery accuracy of deleted messages. Closest new work; read in full before the related-work section is final (queue task 15).
- Walidain and Firmansyah, "Digital Forensic Recovery and Analysis of WhatsApp Artifacts on Android Using the NIST Framework", IJBTOB 2026 (no DOI). Logical ADB acquisition on unrooted Android 14 with Autopsy; the abstract reports that deleted text messages could not be recovered at all. Not a validation of recovery accuracy.
- Chain-of-custody hits are blockchain-ledger proposals; none is a per-entry examiner-signed log in a mobile tool, but the signed log is not claimed as novel either (it is standard practice, see "Not novel").

Effect on the claim: kill criterion not met by these abstracts; claim unchanged. Not validated by this search.

## Kill criterion
If a paper already reports measured accuracy of WhatsApp deleted-message recovery against ground truth, the claim narrows to crypt15-era schema coverage and the custody/inconclusive design.

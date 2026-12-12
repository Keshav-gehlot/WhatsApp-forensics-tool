# WhatsApp Forensicator – novelty position (4 Dec 2026)

Status: **candidate claim, not a proven novelty.** A search can show that something *was* done; it can never show that nothing was. This claim has to survive full-text reading of the closest work and an adversarial internal review before it goes into the paper. Written 4 Dec 2026 after targeted searches (OpenAlex title search + web); not a systematic review.

## Not novel (cite, don't claim)
- **Decrypting crypt12, crypt14 and crypt15.** The open-source *wa-crypt-tools* (ElDavoo, 2022–, citable) and other public tools already do this. Prabowo et al. (2025) show crypt14 key extraction and decryption. Sahya, Cahyani & Prayudi (ICoSEIT 2026) evaluate a structured WhatsApp-decryption workflow.
- **Parsing msgstore.db artefacts:** Anglano 2014; Walnycky et al. 2015; Sudiana et al. 2024 (disappearing messages).
- **"Supports crypt15" is a feature, not a contribution.**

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

## Kill criterion
If a paper already reports measured accuracy of WhatsApp deleted-message recovery against ground truth, the claim narrows to crypt15-era schema coverage and the custody/inconclusive design.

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

## Kill criterion
If a paper already reports measured accuracy of WhatsApp deleted-message recovery against ground truth, the claim narrows to crypt15-era schema coverage and the custody/inconclusive design.

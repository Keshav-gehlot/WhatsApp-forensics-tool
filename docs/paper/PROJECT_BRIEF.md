# WhatsApp Forensicator (research paper) — project brief

## In one line
Offline forensics tool for **lawfully extracted** Android WhatsApp data (crypt12 / crypt14 / crypt15 backups), and a paper describing it.

## Paper
- Maintain the draft in `docs/paper/`.
- Describe the **actual implementation**, the validation method and chain of custody — nothing the tool doesn't do.
- Build a validation suite on **synthetic backups**.
- Report unsupported cases as **inconclusive**, never as a guess.
- See also `docs/LEGAL_AND_ETHICS.md`.

## App work (separate, done by the app build run)
Deleted-message carving, confirmed chain-of-custody logging, timeline reconstruction, a Windows installer (Inno Setup + adb) via Releases, and tests for large or interrupted backups.

## Blocked on Keshav
- Validation against real backups.

## Status (2 Dec 2026)
- No paper draft in `docs/paper/` yet.
- Target venue: IEEE Access (open access with an article fee; check the current JCR quartile); stretch target IEEE TIFS if the measured-error-rate study is strong. Keshav decided 4 Dec 2026: all papers go to IEEE. IEEE Access rules (docs/paper/IEEE_AUTHOR_GUIDELINES.md, read 4 Dec 2026): its own Access template (not plain IEEEtran), under 20 pages recommended, bios for all authors, binary accept/reject so submit only when complete, APC US$2,160, AI-use statement in Acknowledgments.
- Length (Keshav, 4 Dec 2026): full paper ≤11 pages, with a condensed 7–8-page version built from the same source – see PAPER_LENGTH_PLAN.md in the paper folder.
- Ethics and publication practice (Keshav, 4 Dec 2026): follow ETHICS_AND_INTEGRITY.md in the paper folder (FFP, ICMJE authorship, AI disclosure, COI, IEC approval and consent where people take part, coordinated disclosure, pre-registered hypotheses, statistics and artifact practice).

## Rules
- Authorised, lawful use only; no capability aimed at third parties.

## Publication standard
Written to the standard of a Q1/Q2 venue reviewer. Acceptance can never be guaranteed; the aim is that nothing a careful reviewer could reject it for is left unfixed.
- Keep a submission checklist for the target venue: template and page limit; anonymisation if double-blind; novelty against the closest prior work; complete related work; threat model and assumptions; reproducible methodology; baselines; statistics (95% CIs, effect sizes, repeated runs); threats to validity and limitations; ethics and legal statement; data and code availability; publication-quality figures; verified references.
- Never invent or embellish results, numbers, citations or novelty. Unmeasured results stay as marked placeholders; unverified citations become [CITATION NEEDED].
- A paper is not "submission-ready" while any placeholder, unverified citation, unrun experiment or synthetic-only result presented as final remains.
- Never commit secrets, credentials or raw/private datasets.

## Source of this brief
Compiled on 2 Dec 2026 (IST) from the project briefs Keshav gave the nightly build agents and from the repository state checked that night. Update this file when the plan changes.

## References, base paper and gap
See [REFERENCES.md](REFERENCES.md): checked references, the base paper(s), and the research gap this work targets.

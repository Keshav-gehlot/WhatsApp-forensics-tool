# Submission checklist — IEEE Access (rules: IEEE_AUTHOR_GUIDELINES.md)

Status 3 Dec 2026. ✅ done and recorded · ❌ open (task named) · ⏳ waits on experiments. Acceptance cannot be guaranteed; this lists what reviewers reject papers for.

## Venue and format
- ✅ Target venue: IEEE Access (Q1/Q2 per Keshav's plan; rolling; binary accept/reject; APC US$2,160) — IEEE_AUTHOR_GUIDELINES.md
- ❌ IEEE Access LaTeX template (ieeeaccess.cls): the draft is in IEEEtran journal mode; move before submission
- ✅ Page counts (14 Dec 2026, after task 14 related-work revision and the task 3 carver paragraph): full 4, condensed 4, no undefined citations; abstract now 234 words (IEEEtran; recount after moving to the Access template). Limits: full ≤11, condensed 7–8; Access recommends under 20
- ✅ 9 Dec 2026: references updated under the 2021+ rule (3 replaced, 1 dropped, 5 originals kept; see REFERENCES.md). Rebuilt: full 4, condensed 4, no undefined citations.
- ✅ Abstract 234 words (14 Dec 2026); no equations or citations — to confirm Access abstract limit in IEEE_AUTHOR_GUIDELINES.md
- ❌ Biographies and photos for all authors (Access requires them)
- ⏳ 10 TBM placeholders left in wa_forensicator.tex

## Integrity, ethics, legal (ETHICS_AND_INTEGRITY.md, LEGAL_NOTES.md)
- ❌ AI-use statement names every AI tool and what it did (Claude drafting; any external AI assessment) — check Acknowledgments against ETHICS_AND_INTEGRITY.md
- ❌ Author list, order, affiliations and COI agreed in writing (ICMJE) — Keshav's decision
- ❌ *Ethical considerations* section complete; ethics committee record cited where people or third-party data are involved
- ❌ Coordinated disclosure done (dates recorded) for any vulnerability or blind spot, or N/A stated
- ❌ Hypotheses and analysis plan pre-registered: EXPERIMENT_PLAN.md drafted 3 Dec 2026; Keshav must fill the [Keshav: …] fields and freeze it (date + commit) before any experiment
- ⏳ ≥3 independent runs, 95 % CIs, effect sizes, no benchmarking crimes — waits on experiments
- ❌ Legal points confirmed in writing (Keshav)
- ❌ Supervisor reply recorded in SUPERVISOR_REVIEW.md (Keshav)
- ❌ Similarity check on the final PDF (SRMIST)

## Content
- ❌ Novelty stated against the closest work, read in full — 14 Dec 2026: Bulla 2026 and Pawlaszczyk 2026 read in full, added to Related Work and Introduction, claim narrowed (NOVELTY.md); still must survive the independent audit (not this team's reading)
- ❌ Every reference verified against its publisher record by the independent audit; no [CITATION NEEDED]; none retracted
- ❌ Related work complete (backward/forward citation chase done by the audit)
- ❌ Threat model / assumptions stated precisely and challenged by a specialist reviewer
- ❌ Method a reader could reproduce; baselines named and justified — scoring rules now executable (validation/score.py, 8 hand-computed tests, 7 Dec 2026); synthetic corpus generator for parser validation (validation/corpus.py, two schema layouts, 12 tests with planted faults, 13 Dec 2026); still open: generator coverage of calls, reactions, edits, groups and media, schema layouts checked against real WhatsApp databases (task 8), and the comparator baseline
- ⏳ Results: every TBM/draft placeholder replaced by measured numbers
- ❌ Threats to validity (internal, external, construct, conclusion) and limitations
- ❌ Data and code availability; tagged release, pinned dependencies, one-command reproduction, figure/table → script map, archived DOI checked after download
- ⏳ Figures ≥300 dpi
- ❌ Independent audit report received and its disagreements recorded (Keshav, 4 Dec 2026)

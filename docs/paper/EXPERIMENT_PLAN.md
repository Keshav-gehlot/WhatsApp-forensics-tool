# Experiment plan (pre-registration) — WhatsApp Forensicator

**Status: DRAFT, NOT YET PRE-REGISTERED.** Written 3 Dec 2026 from the paper's own evaluation section by the drafting session (Claude). It becomes a pre-registration only when Keshav freezes it: record the date and the commit hash under "Freeze" below, before any test data, real backup, real capture or cloud measurement is analysed. After the freeze, every change goes into the deviations log with date and reason; nothing is edited silently. Fields marked [Keshav: …] are decisions for the author.

## Freeze
- Frozen on: [Keshav: date] · commit: [Keshav: hash] · ethics/legal prerequisites met: [Keshav: record reference]

## Questions and hypotheses
- RQ1 (parser validation, synthetic databases): H1 — exact-match recall of live messages is at least 0.99 for every supported schema version. Primary outcome: exact-match recall per schema version.
- RQ2 (deleted-message recovery, consented real backups only): no directional hypothesis; this is a measurement. Primary outcome: exact and partial recall of deleted messages, false-discovery rate and inconclusive coverage, per WhatsApp version, Android version and backup format. Synthetic databases are NOT used for RQ2 (paper, Section on the validation method).
- RQ3: H3 — the RQ1 rates measured on synthetic databases fall inside the 95 % interval of the rates measured on consented real backups for live messages. A failure of H3 is reported as a finding about synthetic validation.
- RQ4 (comparison): H4 — no hypothesis on direction; both tools get byte-identical inputs; artefacts the comparator does not claim to support are "unsupported", not failures. Comparator: [Keshav: which open-source tool and version].

## Design
- Unit of analysis: one corpus run (one device, one account pair, one script execution). Records inside a run are not independent replicates.
- Corpus: scripted, non-sensitive message set with markers in a sidecar file; marker-free control set matched by position and time (marker effect).
- Deletions are made inside the app at scripted times.
- Cells: WhatsApp version × Android version × backup format (crypt12/14/15) × live-database vs backup. [Keshav: the exact cells, limited by available devices].
- Sample size: runs per cell fixed before data collection. Rule: enough runs that the cluster-bootstrap 95 % interval half-width on pooled recall is at most 0.05, estimated from a pilot of 3 runs that is reported separately and not reused. [Keshav: confirm the half-width target].

## Analysis
- Matching rules, metrics, Wilson intervals per run, cluster bootstrap over runs, Kendall distance with ties excluded and counted: exactly as in the paper's Metrics section.
- Accuracy reported both conditional on a conclusive answer and unconditional (inconclusive counted as a miss).

## Prerequisites (do not start without them)
- SRMIST ethics committee approval and informed consent of every volunteer (docs/ethics/); fresh study-only accounts; no third-party data. LEGAL_NOTES.md followed.
- Carver extended to the WAL and journal before RQ2 if WAL carving is to be claimed.

## Stopping and exclusion rules
- A run is excluded only for a recorded procedural failure (wrong script executed, device fault) decided before its results are looked at; every exclusion is listed in the paper.

## Rules common to every analysis
- At least 3 independent runs per cell; 95 % intervals; effect sizes with their intervals; all runs reported, including failed and inconclusive ones.
- No benchmarking crimes (van der Kouwe et al., EuroS&P 2019): same inputs, same hardware class and versions for every system compared; versions and configurations recorded.
- Multiple comparisons: Holm correction across the primary hypotheses of this plan.
- Negative and null results are reported in the paper.

## Deviations log
| Date | Change | Reason | Effect on results |
|---|---|---|---|

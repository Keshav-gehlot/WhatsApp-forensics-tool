# WhatsApp Forensicator (paper) — references, base papers and research gap

## How these references were checked
Every paper below was looked up on 2 Dec 2026 in OpenAlex (by DOI or title) or arXiv, and its title, first author and year matched; DOIs were corrected where the lookup showed a different one. Standards and web pages are listed separately and were not checked that way. This list comes from targeted searches, **not a systematic literature review**: the gap statement is a working position to be confirmed, not a novelty claim. Never cite a paper in the manuscript without reading it.

## Base paper(s)
- **[anglano2014]** Cosimo Anglano. "Forensic analysis of WhatsApp Messenger on Android smartphones". *Digital Investigation*, 2014. https://doi.org/10.1016/j.diin.2014.04.003
  - *Why it is the base:* The reference forensic analysis of WhatsApp on Android: which artefacts exist, where, and how they correlate. Forensicator works from lawfully extracted encrypted backups (crypt12/14/15) and adds validated recovery, chain of custody and explicit "inconclusive" results.

## The gap we are trying to fill
Published WhatsApp forensics (Anglano 2014; Walnycky et al. 2015) analyses databases and artefacts of older app versions, often on rooted devices; network-side work (Karpisek et al. 2015) decrypts call signalling. **Prabowo et al. (2025) already show key extraction and decryption of msgstore.db.crypt14**, so decryption by itself is not new. In the literature checked for this file we did not find peer-reviewed work that:
1. supports **crypt15** as well as crypt12/crypt14 in one **offline tool** for lawful extractions;
2. **validates** deleted-message recovery and timeline reconstruction against a **synthetic ground-truth corpus** (in the spirit of Nemetz et al.'s SQLite corpus), with measured accuracy;
3. records a **verifiable chain of custody** for every step and reports unsupported cases as **inconclusive** instead of guessing.

That is the paper's gap. Read Prabowo et al. (2025) and Sudiana et al. (2024) in full and state precisely what the tool adds.

## Related work by theme

### Messaging-app forensics on Android
- **[anglano2014]** Cosimo Anglano. "Forensic analysis of WhatsApp Messenger on Android smartphones". *Digital Investigation*, 2014. https://doi.org/10.1016/j.diin.2014.04.003
- **[karpisek2015]** Filip Karpisek et al. "WhatsApp network forensics: Decrypting and understanding the WhatsApp call signaling messages". *Digital Investigation*, 2015. https://doi.org/10.1016/j.diin.2015.09.002
- **[walnycky2015]** Daniel Walnycky et al. "Network and device forensic analysis of Android social-messaging applications". *Digital Investigation*, 2015. https://doi.org/10.1016/j.diin.2015.05.009
- **[anglano2017telegram]** Cosimo Anglano et al. "Forensic analysis of Telegram Messenger on Android smartphones". *Digital Investigation*, 2017. https://doi.org/10.1016/j.diin.2017.09.002
- **[wu2017]** Songyang Wu et al. "Forensic analysis of WeChat on Android smartphones". *Digital Investigation*, 2017. https://doi.org/10.1016/j.diin.2016.11.002
- **[sudiana2024]** Dodi Sudiana et al. "Forensic Analysis of WhatsApp Disappearing Message on Unrooted Android Using Mobile Device Forensics Methodology NIST SP 800-101r1". *Evergreen*, 2024. https://doi.org/10.5109/7172316

### SQLite deleted-record recovery and test corpora
- **[jeon2012]** Sangjun Jeon et al. "A recovery method of deleted record for SQLite database". *Personal and Ubiquitous Computing*, 2012. https://doi.org/10.1007/s00779-011-0428-7
- **[nemetz2018]** Sebastian Nemetz et al. "A standardized corpus for SQLite database forensics". *Digital Investigation*, 2018. https://doi.org/10.1016/j.diin.2018.01.015

### Chain of custody and forensic method
- **[giova2011]** Giuliano Giova. "Improving Chain of Custody in Forensic Investigation of Electronic Digital Systems". *International Journal of Computer Science and Network Security*, 2011.
- **[garfinkel2010]** Simson L. Garfinkel. "Digital forensics research: The next 10 years". *Digital Investigation*, 2010. https://doi.org/10.1016/j.diin.2010.05.009

### Found on IEEE Xplore (2 Dec 2026)
- **[prabowo2025]** Wahyu Adi Prabowo et al. "WhatsApp Mobile Applications in the Lens of Digital Forensics: Deciphering the Msgstore.db.crypt14 File". *Journal of Cyber Security and Mobility*, 2025. https://doi.org/10.13052/jcsm2245-1439.1443
- **[doganay2026]** Hamza Aytac Doganay and Halil Ibrahim Bulbul. "Forensic Reconstruction and Recall-Event Assessment of Unsupported iOS Messaging Artifacts: A Turkcell BiP Parser". *IEEE Access*, 2026. https://doi.org/10.1109/ACCESS.2026.3737731

### Found on Google Scholar and ACM DL (2 Dec 2026)
- **[onik2025]** Abdur Rahman Onik et al. "A Systematic Literature Review of Secure Instant Messaging Applications from a Digital Forensics Perspective". *ACM Computing Surveys*, 2025. https://doi.org/10.1145/3727641
- **[irfandhia2022]** M. D. Irfandhia et al. "Forensic Investigation Analysis of WhatsApp Messenger and Telegram Messenger on Android Based Device". *IEEE ICoSEIT*, 2022. https://doi.org/10.1109/ICoSEIT55604.2022.10030029
- **[sulisdyantoro2023]** D. Sulisdyantoro and M. I. Marzuki. "Identification of Whatsapp Digital Evidence on Android Smartphones using The Android Backup APK (Application Package Kit) Downgrade Method". *Journal of Integrated and Advanced Engineering*, 2023. https://doi.org/10.51662/jiae.v3i1.70
- **[fabrega2024]** Andres Fabrega et al. "Injection Attacks Against End-to-End Encrypted Applications". *IEEE Symposium on Security and Privacy*, 2024. https://doi.org/10.1109/SP54263.2024.00082

## Standards, datasets and web sources (not checked against OpenAlex)
- See also `docs/LEGAL_AND_ETHICS.md` in this repository.

## IEEE Xplore search (2 Dec 2026)
IEEE Xplore was searched through a web search restricted to ieeexplore.ieee.org (the site and its API are not reachable directly from the build environment); every hit kept above was then confirmed in OpenAlex by its DOI.
- Query: "WhatsApp forensic analysis Android database recovery"
- Finding: Prabowo et al. (2025) already extract the key and decrypt msgstore.db.crypt14 with WhatsApp-Key-Database-Extractor, so decrypting crypt14 alone is NOT a gap; see the revised gap statement.

## Google Scholar and ACM Digital Library search (2 Dec 2026)
Google Scholar result pages were read through a web scraper; ACM DL was searched with a web search restricted to dl.acm.org. Every paper kept was confirmed in OpenAlex (title, first author, year) and its DOI recorded.
- Query: [Google Scholar, since 2020] WhatsApp crypt15 OR crypt14 backup forensic deleted messages
- Query: [ACM DL] WhatsApp forensics Android messaging app artifacts
- Finding: Onik et al. (2025, ACM CSUR) is the most recent systematic review of messaging-app forensics and should anchor the related work. Several practitioner papers already decrypt crypt14 with existing tools (Irfandhia 2022, Sulisdyantoro 2023, Prabowo 2025). Fábrega et al. (IEEE S&P 2024) show attackers can inject content into WhatsApp backups, which strengthens the case for chain of custody and integrity checks in the tool.

## 2021+ reference rule (9 Dec 2026)
Keshav's rule: cite work from 2021 or later; an older entry stays only as the original source of a method, technology or dataset, or as named closest prior art. Superseded entries are commented in `references.bib` and no longer cited; nothing was deleted.
- Replaced: giova2011 → elgohary2022 (chain of custody, IEEE Access 2022); anglano2017telegram → fernandez2022telegram (Telegram Desktop memory artefacts, FSI: Digital Investigation 2022); wu2017 → salamh2021 (Android and iOS app forensics, IEEE Access 2021). Metadata (authors, title, venue, year, DOI) checked against OpenAlex on 9 Dec 2026; the papers themselves were not read in full.
- Dropped: walnycky2015 (karpisek2015 already covers WhatsApp network forensics).
- Kept as originals (5): garfinkel2010 (known error rates), jeon2012 (SQLite deleted-record recovery), anglano2014 (first WhatsApp Android database analysis), karpisek2015 (WhatsApp network protocol decryption), nemetz2018 (SQLite test corpus, closest prior art).
- Printed bibliography after the change: 15 entries, 10 from 2021+, 5 kept originals.

## Closest work added 14 Dec 2026 (AUTOPILOT task 14)
- **[bulla2026]** Tarun Preetham Bulla. "Failure Transparency in Android Forensic Parsing Under Schema and Representation Drift: A Controlled ALEAPP Microbenchmark". Research Square preprint (not peer reviewed), 2026. https://doi.org/10.21203/rs.3.rs-10927741/v1
- **[pawlaszczyk2026]** Dirk Pawlaszczyk. "Recovering Deleted and Manipulated Records from SQLite Databases: A Reproducible Benchmark of SQLite Forensic Tools". ScienceOpen Preprints (not peer reviewed), 2026. https://doi.org/10.14293/PR2199.004813.v1
- Both read in full; metadata checked against Crossref and OpenAlex (no retraction or update notice). Not publisher-verified by the independent audit. If either is published in a journal before submission, cite the journal version. See NOVELTY.md.

## Still to do before submission
- [ ] Search for 2020–2026 work on *WhatsApp crypt14/crypt15*, *msgstore.db* recovery and *messaging-app forensic tool validation* (FSI:DI, DFRWS, IEEE Access, Computers & Security).
- [ ] Add NIST SP 800-101 Rev. 1 (*Guidelines on Mobile Device Forensics*) as a standard if the paper follows it.

BibTeX for every paper above: `docs/paper/references.bib`.

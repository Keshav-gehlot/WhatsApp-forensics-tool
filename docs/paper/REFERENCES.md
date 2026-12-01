# WhatsApp Forensicator (paper) — references, base papers and research gap

## How these references were checked
Every paper below was looked up on 2 Dec 2026 in OpenAlex (by DOI or title) or arXiv, and its title, first author and year matched; DOIs were corrected where the lookup showed a different one. Standards and web pages are listed separately and were not checked that way. This list comes from targeted searches, **not a systematic literature review**: the gap statement is a working position to be confirmed, not a novelty claim. Never cite a paper in the manuscript without reading it.

## Base paper(s)
- **[anglano2014]** Cosimo Anglano. "Forensic analysis of WhatsApp Messenger on Android smartphones". *Digital Investigation*, 2014. https://doi.org/10.1016/j.diin.2014.04.003
  - *Why it is the base:* The reference forensic analysis of WhatsApp on Android: which artefacts exist, where, and how they correlate. Forensicator works from lawfully extracted encrypted backups (crypt12/14/15) and adds validated recovery, chain of custody and explicit "inconclusive" results.

## The gap we are trying to fill
Published WhatsApp forensics (Anglano 2014; Walnycky et al. 2015) analyses databases and artefacts of older app versions, often on rooted devices; network-side work (Karpisek et al. 2015) decrypts call signalling. In the literature checked for this file we did not find peer-reviewed work that:
1. processes **current encrypted backup formats (crypt14/crypt15)** from lawful extractions in an **offline tool**;
2. **validates** deleted-message recovery and timeline reconstruction against a **synthetic ground-truth corpus** (in the spirit of Nemetz et al.'s SQLite corpus), with measured accuracy;
3. records a **verifiable chain of custody** for every step and reports unsupported cases as **inconclusive** instead of guessing.

That is the paper's gap. Sudiana et al. (2024) on disappearing messages is the closest recent work found.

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

## Standards, datasets and web sources (not checked against OpenAlex)
- See also `docs/LEGAL_AND_ETHICS.md` in this repository.

## Still to do before submission
- [ ] Search for 2020–2026 work on *WhatsApp crypt14/crypt15*, *msgstore.db* recovery and *messaging-app forensic tool validation* (FSI:DI, DFRWS, IEEE Access, Computers & Security).
- [ ] Add NIST SP 800-101 Rev. 1 (*Guidelines on Mobile Device Forensics*) as a standard if the paper follows it.

BibTeX for every paper above: `docs/paper/references.bib`.

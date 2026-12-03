# Form A draft: WhatsApp Forensicator

*Draft. Copy onto the official SRMIST Form A after checking every field. Fields marked `[Keshav: …]` need your input.*

| Field | Proposed entry |
|---|---|
| 1. Title of the project | Measuring the error rates of an offline forensic tool for Android WhatsApp backups using a consented, scripted chat corpus (WhatsApp Forensicator) |
| 2. Investigator (name, department, course) | [Keshav: full name, department, B.Tech programme and year, register number] |
| 3. Guide / co-guide / co-investigators (designation, department) | [Keshav: guide's name and designation] |
| 4. Date of approval by SRM Scientific Committee | [Keshav: obtain first] |
| 5. Sources of funding | [Keshav: none / department / other]. No commercial sponsor; no conflict of interest [confirm]. |
| 6. Primary and secondary objectives | Primary: measure the tool's recall and precision for messages, media, timestamps and deleted-message carving on real WhatsApp backups with known ground truth. Secondary: measure the inconclusive rate and the failure modes by backup format (crypt12/14/15). |
| 7. Background and justification | Forensic tools for WhatsApp backups are used in investigations, but their error rates are rarely measured against known ground truth. Real users' backups cannot be used: they contain messages of people who never consented. This study creates real backups whose entire content is known and consented, by having volunteers chat only with each other from a script. |
| 8. Study hypothesis / research question | The tool's message-level recall on consented backups is at least [Keshav: pre-registered value]. Every unsupported case is reported as inconclusive rather than guessed. |
| 9a. Study design | Prospective measurement study with a scripted, consented corpus. Volunteers create new WhatsApp accounts on test phones (provided by the investigator where possible) and exchange only messages, media and deletions from a supplied script, in small groups of consenting participants. Backups are then extracted with the owner present and analysed offline. |
| 9b. Sample size with justification | [Keshav: number of participants and scripted conversations from the pre-registered analysis plan.] The unit of analysis is the scripted message or artefact; the corpus size is set so that recall can be estimated with a 95% CI of half-width ≤ [Keshav: value]. |
| 9c. Number of groups | One group, in chat subgroups of 2–5 participants. |
| 9d. Inclusion criteria | Adults (18+) willing to use a new WhatsApp account (a new number or SIM provided by the investigator, or their own spare number) only for this study. |
| 9e. Exclusion criteria | Under 18; anyone unwilling to use a fresh account; anyone in a dependent relationship with the investigator or guide. |
| 9f. Intervention | Using a fresh WhatsApp account for scripted chats for [Keshav: duration], then allowing a backup of that test account to be extracted. |
| 9g. Control | None. Ground truth is the script plus participants' own record of deletions. |
| 9h. Dosages of drug | Not applicable (no drug or medical procedure). |
| 9i. Investigations / procedures | Participants send only the scripted, non-sensitive content (no real personal information, photos of people or locations). The investigator extracts the test account's backup with the participant present, records hashes in the chain-of-custody log, and runs the tool offline. After extraction the test account is deleted. |
| 9j. Randomisation | Not applicable. |
| 9k. Allocation concealment | Not applicable. |
| 9l. Blinding | Not applicable. |
| 9m. Brief procedure | Consent → set up the fresh account on a test phone → scripted chats over [Keshav: days] → backup extraction with the participant present → offline analysis → account deleted. |
| 10. Setting of recruitment | Adult volunteers from SRMIST (students/staff) who respond to a notice; no one in a dependent relationship with the investigator or guide is approached directly; [Keshav: confirm]. |
| 11. Period of recruitment | [Keshav: e.g. 4 weeks starting after approval] |
| 12. Potential risks | Minimal. Content is scripted and non-sensitive, so no real private messages are involved. Residual risk: phone numbers and profile names of the test accounts, reduced by using study SIMs and pseudonymous profile names and by keeping backups encrypted and off public repositories. |
| 13. Expected benefits to the participant | No direct benefit. Participants help measure the reliability of forensic tools used in investigations. |
| 14. Exemption from informed consent? | No. Written informed consent from every participant. |
| 15. Consent forms Part 1 and 2 in English and Tamil enclosed? | English drafts enclosed; Tamil translation [Keshav: by a fluent Tamil speaker]. |
| 16. Children's assent | Not applicable: participants under 18 are excluded. |
| 17. Case report (data collection) form enclosed? | Yes: DATA_COLLECTION_FORM.md. |

## Data protection (attach as an annex)
- **Collected:** encrypted WhatsApp backups of study-only accounts, scripted content only. Phone numbers are study SIMs; profile names are pseudonyms.
- **Storage:** backups and decryption keys on an encrypted drive held by the investigator; never committed to GitHub. Only aggregate error rates and the script itself are published.
- **Retention:** backups deleted [Keshav: e.g. 12 months after publication].
- **Law:** every backup is extracted with the account owner's written consent (IT Act s.43). Designed to meet the DPDP Act s.17(2)(b) research exemption and Second Schedule standards. See docs/paper/LEGAL_NOTES.md and docs/LEGAL_AND_ETHICS.md.

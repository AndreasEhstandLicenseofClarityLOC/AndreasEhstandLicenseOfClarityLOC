# Can I still stop the write?

AI generated the explanatory text. The demo runs fixed rules in your browser. [Privacy and reuse](https://andreasehstandlicenseofclarityloc.github.io/AndreasEhstandLicenseOfClarityLOC/meeting-review/handover/#info-en) · [Datenschutz und Nutzung](https://andreasehstandlicenseofclarityloc.github.io/AndreasEhstandLicenseOfClarityLOC/meeting-review/handover/#info-de)

Andreas Ehstand · Individual experiment · 26 December 2026

**[Run the experiment](https://andreasehstandlicenseofclarityloc.github.io/AndreasEhstandLicenseOfClarityLOC/meeting-review/handover/#en)** · **[Auf Deutsch ausprobieren](https://andreasehstandlicenseofclarityloc.github.io/AndreasEhstandLicenseOfClarityLOC/meeting-review/handover/#de)** · [Local SQLite results](sqlite-results.json) · [Blank comparison sheet](observations.csv)

What happens if a review result becomes unavailable after a write is queued? The browser runs both rules in memory. It sends no command to any external service. Each run starts with an empty queue. The original review result is taken as given.

## What changed in the local runs?

**Timing.** [Ise’s comparison](https://lists.w3.org/Archives/Public/public-hai-teams/2026Dec/0006.html) uses two identical records for a fictional publication with assumed times. The records alone leave open whether the publisher considered the review. Our experiment tests a separate question. A rule that checked only when queuing still wrote the row when the review result became unavailable between the decision and the write. A rule that checked again at the write stopped it. This result is specific to the two rules. An unavailable report alone says nothing about whether a person withdrew permission.

**Pending work.** In [Kai Karlstrom’s cases B and C](https://gist.github.com/kkrlstrm/301a6d80d981339e96f635bb07e9dba6/7194bdd5a70dd6a431f01a3fb3405b0780ece75d), the only change in the inputs is whether a new rule applies to pending orders. Our SQLite query matched both published answers for all 15 cases. Reordering the policy and approval lists in 22 further runs left each case’s answers unchanged. The source credits Rajesh Soma and Xinghua Zhao. [Guigui Wang reported a separate replay](https://lists.w3.org/Archives/Public/public-agent-conformance/2026Dec/0111.html).

The browser computes the eight timing results and compares them with saved SQLite observations. The B/C selector displays saved policy findings. The expected answers were visible during development. Both programs come from this project. A different team’s own implementation would provide a stronger comparison.

## One observation would help

Which public field shows that a change reached the intended task in time? A useful observation includes the format and version, a link to the field, its scope and what remains unknown. The sheet is optional. Please keep private logs out of the [moderated discussion](https://www.w3.org/community/hai-teams/2026/12/15/can-your-meeting-tool-tell-a-publisher-which-text-someone-checked/#respond).

This is an individual contribution. The [Community Group](https://www.w3.org/community/hai-teams/) has not adopted it. No W3C endorsement is implied. Original protected material in this folder, including the browser demo, text and results, is covered by the existing [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/) terms. The repository’s general Apache notice does not grant an additional licence for this exercise. Existing grants and statutory exceptions remain intact. You can link to the test and share your own observations in your own words. For other uses of protected material, [contact Andreas Ehstand](../../IMPRESSUM.md). Embedded fonts retain their own SIL Open Font License. The external sources retain their respective terms.

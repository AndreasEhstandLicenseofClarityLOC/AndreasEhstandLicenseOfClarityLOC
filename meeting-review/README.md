# Same minutes. Different evidence. What can a publisher say?

**A short exercise for people who build meeting tools, publishing systems and AI agents.**  
Andreas Ehstand · Individual discussion note · 15 December 2026

[Read the public discussion](https://lists.w3.org/Archives/Public/public-hai-teams/2026Dec/0001.html) · [Join the Community Group](https://www.w3.org/community/hai-teams/join) · [Group and scope](https://www.w3.org/community/hai-teams/)

[Interactive demo and 90-second walkthrough](https://augmanitai.com/en/meeting-review/)

[Can I still stop the write? Try the handover experiment in English or German](https://andreasehstandlicenseofclarityloc.github.io/AndreasEhstandLicenseOfClarityLOC/meeting-review/handover/)

[See the separate run of 35 review cases and seven team changes](run.md)

[A counterexample for review records across team changes](policy-handoff.md)

## Start with two records

Xinghua Zhao contributed [TCEP 0.1](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/README.md) to the conversation. Open the two files below. Compare the meeting record first. Then look for the evidence that a particular person examined a specific text.

| File in Zhao’s test suite | What the file contains | Expected result for human review |
|---|---|---|
| [A · invalid/01](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases/invalid/01-meeting-record-alone.json) | Minutes recording approval, with no review receipt | NOT_EVALUABLE |
| [B · valid/06](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases/valid/06-meeting-record-plus-receipt.json) | The same minutes, with a separate review receipt | ESTABLISHED |

The claim, meeting records, configurations, participant sets and trusted keys match as parsed JSON values. The receipt list changes. File identifiers differ. These are [the author’s expected results](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases/expected.json). The comparison checks the published data. It does not independently validate the receipts or establish what a person actually read.

There is a third useful check. In [valid/03](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases/valid/03-rejected-decision-still-review.json) the reviewer rejects the text. That still counts as a review under this profile.

## A question the publisher still has to answer

Did the examination happen **before publication**? A review timestamp is a claim about a time. The publisher also needs an event to compare it with and a policy for which times to accept. [TCEP section 6](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/spec/tcep-0.1.md) explains the limits of the time evidence.

What happens in your format if a record arrives after publication but describes an earlier review? Can a receiver distinguish the evidence it had when it published from the evidence it can reconstruct later?

### A public publishing run

In the *Content Negotiation by Profile* run, Echidna records the address of the published version and when it reported publication. The run cites a Dataset Exchange Working Group resolution to publish working drafts automatically. Whether a person reviewed that version before publication and what review evidence the publisher had at the time remain open in these records. [Run status](https://labs.w3.org/echidna/api/status?id=2f5eb4e4-1688-4cc7-9364-7aae929d494b) · [Resolution](https://www.w3.org/2023/08/23-dxwg-minutes.html#r02) · [Published draft](https://www.w3.org/TR/2026/WD-dx-prof-conneg-20260703/)

[Zhao’s public walkthrough of the two test records](https://lists.w3.org/Archives/Public/public-hai-teams/2026Dec/0003.html)

## Contribute one field or one reading

Choose the part you know best.

- **Meeting tools.** Which field links a review to a precise revision? If there is no such field, can the receiver tell that the format lacks it?
- **Publishers.** Which event marks publication in your system? Which source supplies its time?
- **Developers.** Read A and B in your own implementation. Name the software version, the evidence you used and any components shared with the original project. The expected answers above are visible, so this is an open exercise.

A short contribution can contain just four items. Name the public format and version, point to one field, state what the receiver may infer, and say what remains unknown. Please leave out private meeting content and personal data. [The group list is public and archived](https://lists.w3.org/Archives/Public/public-hai-teams/). You can also [join the group](https://www.w3.org/community/hai-teams/join) to help develop the next test.

## Beyond one meeting

When the team changes, a record can still describe its original team. Whether the new team may rely on that record is a separate question. Compare the [historical claim](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases/valid/04-historical-claim-after-change.json) with [the change cases](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases/change.json). Which change would require your service to ask for a new check?

The wider question is what people can accomplish together as they add agents, tools or devices, and which previous results still apply. The group decides its own work. This independent exercise is not a W3C report, an adopted test or an IETF standard.


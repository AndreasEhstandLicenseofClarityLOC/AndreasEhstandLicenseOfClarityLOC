# Which reviews still count when the team changes?

Andreas Ehstand · Individual exercise · 15 December 2026

A separate local implementation reproduced the published expectations for **35 review cases and seven team changes** in [Xinghua Zhao’s TCEP 0.1 test suite](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/spec/tcep-0.1.md). This was an open comparison. The expected answers were known in advance.

## Three results worth discussing

- **Two records with the same minutes.** In [A](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases/invalid/01-meeting-record-alone.json), the minutes alone leave the review unestablished. In [B](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases/valid/06-meeting-record-plus-receipt.json), the review receipt qualifies. In the parsed records, only the case identifier and receipt list differ.
- **A review can end in rejection.** In [valid/03](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases/valid/03-rejected-decision-still-review.json), the decision is to reject the text. The evidence still establishes a review under the profile.
- **One departure, two outcomes.** [Changes 05 and 06](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases/change.json) use the same new team roster. In 05, two reviewers were required and one remains. A new review is required. In 06, the remaining reviewer alone met the original requirement. The earlier review carries forward under this proposed rule.

| What the program checked | Observed outcome |
|---|---|
| 35 original cases | 8 established, 27 could not be established |
| 7 team changes | 1 unchanged, 2 carry forward, 3 require review, 1 cannot be evaluated |

The signed review payloads in the eight positive cases contain a claimed review time. None includes a publication time or the time the publishing service received the evidence. What could that service establish at the moment it published?

## How to reproduce this comparison

The [reader](compare.py) uses Git to read JSON objects from the [pinned repository](https://github.com/zhaoxinghua09-cell/team-change-evidence/tree/218a2149a14ff9b32479dc30cf20eba77c0d147d). It uses its own evaluation logic and PyCryptodome to check Ed25519 signatures. The original implementation was not run. The profiles, public fixtures, trust inputs and expected answers are shared. The local run used Python 3.14.4 and pycryptodomex 3.23.0.

With Git, Python and pycryptodomex already available, the commands below fetch the source and run the local comparison from the directory containing the reader.

```sh
git clone --bare https://github.com/zhaoxinghua09-cell/team-change-evidence.git source.git
python -B compare.py source.git
```

[Recorded output](results.json) · [Expected review results](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases/expected.json) · [Expected team changes](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases/change.json)

The comparison covers each specified outcome, required reason and named reviewer in these files. It does not check every possible input, establish anyone’s real identity, show that a person read a document, or measure team performance. This exercise has no standards status.

[Return to the exercise](README.md) · [Public discussion](https://lists.w3.org/Archives/Public/public-hai-teams/) · [Join the Community Group](https://www.w3.org/community/hai-teams/join)

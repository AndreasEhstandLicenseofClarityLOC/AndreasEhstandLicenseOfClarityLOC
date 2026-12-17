# The same team change can require two different review results

Andreas Ehstand · Individual research note · 17 December 2026

Two published tests for persistent human–AI teams begin with an established review of the same text. Both start with the same team, end with the same smaller team and retain the same qualified reviewer. One requires a new review. The other carries the earlier review forward. The earlier review policies required two reviewers and one reviewer, respectively. [TCEP 0.1 test cases 05 and 06](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases/change.json)

| Fixture | Reviewers required by the original policy | Reviewers still qualified | TCEP result |
| --- | ---: | ---: | --- |
| `change-05-quorum-two-bob-removed` | 2 | 1 | `REVIEW_REQUIRED` |
| `change-06-unrelated-bob-removed-alice-sufficient` | 1 | 1 | `CARRY_FORWARD` |

Any handoff summary that retains only the text digest, both roster digests, the earlier verdict and the surviving reviewers makes these two cases indistinguishable. It gives the receiver the same inputs for two different results. A receiver that recomputes the TCEP result needs the exact earlier policy, which defines how many reviewers are required. The signed payload binds a digest of that policy as well as digests of the text and the participant set. [TCEP 0.1 profile](https://github.com/zhaoxinghua09-cell/team-change-evidence/blob/218a2149a14ff9b32479dc30cf20eba77c0d147d/spec/tcep-0.1.md)

## The exchange test

Nine original JSON files were carried as byte-preserving RDF entities in a PROV-O collection. RDFLib 7.6.0 and Oxigraph 0.5.14 each read the JSON-LD input and each read N-Triples emitted by the other. All four paths recovered the same nine source files byte for byte. One pinned TCEP reader reevaluated the seven published transitions from each recovered set. Each path returned one unchanged case, two that carried forward, three that required a review and one that remained unevaluable. The test measures evidence recovery and review reassessment on those fixtures. The receiving service’s authority to act and the time when it received the evidence are outside this run. [PROV-O](https://www.w3.org/TR/prov-o/) · [JSON-LD](https://www.w3.org/TR/json-ld11/) · [N-Triples](https://www.w3.org/TR/n-triples/) · [Existing TCEP reader and baseline](https://github.com/AndreasEhstandLicenseofClarityLOC/AndreasEhstandLicenseOfClarityLOC/blob/eed5554467880e4f7d1fa5434e84a66965c053a4/meeting-review/run.md)

## Reproducing the policy counterexample

This check uses the [pinned `compare.py`](https://github.com/AndreasEhstandLicenseofClarityLOC/AndreasEhstandLicenseOfClarityLOC/blob/eed5554467880e4f7d1fa5434e84a66965c053a4/meeting-review/compare.py) and a bare clone of the [fixture repository](https://github.com/zhaoxinghua09-cell/team-change-evidence) named `tcep.git` in the same directory. It recomputes the two outcomes from the native records. The exchange test above additionally passes those records through the two RDF engines.

```python
from hashlib import sha256
from pathlib import Path
from subprocess import check_output

reader = Path("compare.py")
expected = "7039c3f4d8667f300845422368c0fa499d5ff96659e4d6071799c88ad21d81e2"
assert sha256(reader.read_bytes()).hexdigest() == expected
import compare as tcep

revision = "218a2149a14ff9b32479dc30cf20eba77c0d147d"


def read(name):
    raw = check_output(["git", "-C", "tcep.git", "cat-file", "blob", f"{revision}:cases/{name}"])
    return tcep.parse(raw)


cases = {entry["id"]: entry for entry in read("change.json")}
ids = ("change-05-quorum-two-bob-removed", "change-06-unrelated-bob-removed-alice-sufficient")
summaries = []
statuses = []
for case_id in ids:
    case = cases[case_id]
    original = read(case["base"])
    receiving = read(case["newRoster"])
    historical, details = tcep.evaluate(original)
    current = tcep.change(original, receiving)
    summaries.append((
        original["claim"]["subjectDigest"],
        original["claim"]["participantSetDigest"],
        tcep.digest(receiving),
        historical["verdict"],
        tuple(current["still"]),
    ))
    statuses.append(current["status"])
    _, policy, _ = details
    print(case_id, policy["quorum"], current["status"])

assert summaries[0] == summaries[1]
assert statuses == ["REVIEW_REQUIRED", "CARRY_FORWARD"]
```

## Reproducing all four exchange paths

The recorded run used Python 3.14.4 and the versions listed in [handoff-requirements.txt](handoff-requirements.txt). From `meeting-review` with those dependencies available, the following commands recreate the input graph and run the four paths. The export retrieves nine source files from the pinned TCEP revision and checks their SHA-256 digests. The replay uses the generated bundle and one pinned TCEP evaluator. [Exporter and replay](handoff.py) · [Cross-engine test](interoperability.py) · [Expected result](interoperability-result.json)

```sh
python -B handoff.py export reference-bundle.jsonld
python -B interoperability.py
```

The seven source transitions are Xinghua Zhao’s published tests. The evidence exchange and the counterexample for the reduced summary are the experiments reported here. [Pinned fixtures](https://github.com/zhaoxinghua09-cell/team-change-evidence/tree/218a2149a14ff9b32479dc30cf20eba77c0d147d/cases)

"""Compare independent RDF recovery paths and check the policy counterexample."""

import base64
import json
from collections import defaultdict
from pathlib import Path

import pyoxigraph
import rdflib
from pyoxigraph import Literal, NamedNode, RdfFormat, parse, serialize

from handoff import COLLECTION, DCT, INPUTS, PROV, RDF, SOURCE, XSD
from handoff import entity, read_pinned_inputs, read_prov, replay_sources, sha256


def recover_with_oxigraph(quads):
    index = defaultdict(set)
    for quad in quads:
        index[quad.subject, quad.predicate].add(quad.object)

    def values(subject, predicate):
        return index[NamedNode(subject), NamedNode(predicate)]

    members = {NamedNode(entity(digest)) for digest in INPUTS.values()}
    if (values(COLLECTION, RDF + "type") != {NamedNode(PROV + "Collection")}
            or values(COLLECTION, PROV + "hadMember") != members):
        raise ValueError("The Oxigraph graph must contain exactly the pinned collection.")

    recovered = {}
    for name, digest in INPUTS.items():
        subject = entity(digest)
        if (values(subject, DCT + "source") != {NamedNode(SOURCE + name)}
                or values(subject, DCT + "identifier") != {Literal("sha256:" + digest)}):
            raise ValueError(f"Evidence identification differs: {name}")
        [literal] = values(subject, RDF + "value")
        if not isinstance(literal, Literal) or literal.datatype != NamedNode(XSD + "base64Binary"):
            raise ValueError(f"Expected a base64Binary record: {name}")
        data = base64.b64decode(literal.value, validate=True)
        if sha256(data) != digest:
            raise ValueError(f"Recovered evidence differs: {name}")
        recovered[name] = data
    return recovered


def counterexample(data, report):
    # replay_sources checks the pinned local reader before importing it.
    import compare as tcep

    cases = {item["id"]: item for item in tcep.parse(data["change.json"])}
    pair = ("change-05-quorum-two-bob-removed", "change-06-unrelated-bob-removed-alice-sufficient")
    summaries = []
    details = []
    for case_id in pair:
        entry = cases[case_id]
        base = tcep.parse(data[entry["base"]])
        new_roster = tcep.parse(data[entry["newRoster"]])
        row = report["transitions"][case_id]
        summaries.append({
            "subject_digest": base["claim"]["subjectDigest"],
            "original_roster_digest": base["claim"]["participantSetDigest"],
            "receiving_roster_digest": tcep.digest(new_roster),
            "historical_verdict": row["historical_review"]["verdict"],
            "remaining_qualified_reviewers": row["receiving_team_review"]["still"],
        })
        details.append({
            "case": case_id,
            "review_policy_digest": base["claim"]["configurationDigest"],
            "required_reviewers": row["required_reviewers"],
            "receiving_review_status": row["receiving_team_review"]["status"],
        })
    if (summaries[0] != summaries[1]
            or details[0]["receiving_review_status"] == details[1]["receiving_review_status"]):
        raise ValueError("The proposed handoff summary did not reproduce the counterexample.")
    return {"same_projected_record": summaries[0], "different_outcomes": details}


def main():
    bundle = Path(__file__).with_name("reference-bundle.jsonld")
    rdf_graph = read_prov(bundle)
    ox_quads = list(parse(input=bundle.read_bytes(), format=RdfFormat.JSON_LD, without_named_graphs=True))
    ox_ntriples = serialize((quad.triple for quad in ox_quads), format=RdfFormat.N_TRIPLES)
    rdf_ntriples = rdf_graph.serialize(format="nt", encoding="utf-8")
    from_ox_nt = rdflib.Graph().parse(data=ox_ntriples, format="nt")
    from_rdf_nt = parse(input=rdf_ntriples, format=RdfFormat.N_TRIPLES, without_named_graphs=True)
    recovered = {
        "RDFLib reads JSON-LD": read_pinned_inputs(rdf_graph),
        "Oxigraph reads JSON-LD": recover_with_oxigraph(ox_quads),
        "RDFLib reads Oxigraph N-Triples": read_pinned_inputs(from_ox_nt),
        "Oxigraph reads RDFLib N-Triples": recover_with_oxigraph(from_rdf_nt),
    }
    baseline = recovered["RDFLib reads JSON-LD"]
    results = {path: replay_sources(data) for path, data in recovered.items()}
    reference = results["RDFLib reads JSON-LD"]
    if any(data != baseline for data in recovered.values()) or any(row != reference for row in results.values()):
        raise ValueError("RDF recovery paths produced different original sources or review outcomes.")
    output = {
        "engines": {"RDFLib": rdflib.__version__, "Oxigraph": pyoxigraph.__version__},
        "paths": list(recovered),
        "unchanged_source_documents_per_path": len(baseline),
        "identical_team_change_outcomes_per_path": len(reference["transitions"]),
        "outcomes": reference["change_outcomes"],
        "policy_counterexample": counterexample(baseline, reference),
    }
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()

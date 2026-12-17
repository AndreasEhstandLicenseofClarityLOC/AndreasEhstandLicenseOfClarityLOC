"""Transfer pinned TCEP fixtures in RDF and replay their team changes offline."""

import argparse
import base64
import hashlib
import json
from collections import Counter
from pathlib import Path
from urllib.request import urlopen

REVISION = "218a2149a14ff9b32479dc30cf20eba77c0d147d"
SOURCE = f"https://raw.githubusercontent.com/zhaoxinghua09-cell/team-change-evidence/{REVISION}/cases/"
INPUTS = {
    "change.json": "dc82646b7c59e5e77cbe219617ba2b88faa1be96200512b72df30b64c15be818",
    "valid/01-one-human-review.json": "a566909990dac26ee210c9136f150cf16c539e8cf9a9546db85cf1eabda5eaeb",
    "rosters/roster-v1.json": "22df17c55a8274f133fbb3176f9d2d25522b9bab82012a3361c10db46454de43",
    "rosters/roster-v2.json": "a5a529b1497814d43c61cfe43886bd52bf4bba760e39633069d085d3d9336ea6",
    "rosters/roster-v1-role-lost.json": "dec276d5dcc632b088d0d8e9d1952386fda90e2472521d8c918d05037b4dae92",
    "rosters/roster-v1-key-rotated.json": "65d6f1e5da2a432e329c3cfe0901e39484dc314078816f7c4f496174ddb2d712",
    "valid/02-quorum-of-two.json": "63dba52058cdcf3f8a3e73f494cc58ae15559d124b2d64451dda0cb73aa73892",
    "rosters/roster-v1-bob-removed.json": "d7851ffd7c622660abc2fead07c870efa9b5bcb085754a0adea5e2ab349abd44",
    "invalid/01-meeting-record-alone.json": "b7f9a3966a5ee39b44e38d662adf5b22fe65330e1a6435286325e8bd0a6e7c2b",
}
READER_SHA = "7039c3f4d8667f300845422368c0fa499d5ff96659e4d6071799c88ad21d81e2"
PROV = "http://www.w3.org/ns/prov#"
DCT = "http://purl.org/dc/terms/"
RDF = "http://www.w3.org/1999/02/22-rdf-syntax-ns#"
XSD = "http://www.w3.org/2001/XMLSchema#"
CONTEXT = {
    "prov": PROV,
    "members": {"@id": PROV + "hadMember", "@type": "@id", "@container": "@set"},
    "source": {"@id": DCT + "source", "@type": "@id"},
    "digest": DCT + "identifier",
    "bytes": {"@id": RDF + "value", "@type": XSD + "base64Binary"},
}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def entity(digest):
    return "https://example.org/evidence/sha256/" + digest


COLLECTION = entity(sha256(json.dumps(INPUTS, sort_keys=True).encode("utf-8")))


def write_new_file(path, content):
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(content)


def export_bundle(path):
    members = [entity(digest) for digest in INPUTS.values()]
    nodes = [{"@id": COLLECTION, "@type": "prov:Collection", "members": members}]
    for name, digest in INPUTS.items():
        source = SOURCE + name
        with urlopen(source, timeout=15) as response:
            data = response.read()
        if sha256(data) != digest:
            raise ValueError(f"Pinned source changed: {name}")
        nodes.append({
            "@id": entity(digest), "@type": "prov:Entity", "source": source,
            "digest": "sha256:" + digest, "bytes": base64.b64encode(data).decode("ascii"),
        })
    write_new_file(path, json.dumps({"@context": CONTEXT, "@graph": nodes}, indent=2) + "\n")


def read_prov(path):
    from rdflib import Graph

    if path.suffix.lower() == ".nt":
        return Graph().parse(path, format="nt")

    document = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(document, dict) or set(document) != {"@context", "@graph"}:
        raise ValueError("The JSON-LD input must be a self-contained graph.")
    nodes = document["@graph"]
    if document["@context"] != CONTEXT or not isinstance(nodes, list):
        raise ValueError("The JSON-LD input must use the embedded context and a flat graph.")
    for node in nodes:
        if not isinstance(node, dict):
            raise ValueError("Each graph member must be a node object.")
        if node.get("@type") == "prov:Collection":
            members = node.get("members")
            if (set(node) != {"@id", "@type", "members"} or not isinstance(node["@id"], str)
                    or not isinstance(members, list) or not all(isinstance(item, str) for item in members)):
                raise ValueError("The collection must name its members by IRI.")
        elif (set(node) != {"@id", "@type", "source", "digest", "bytes"}
              or not all(isinstance(value, str) for value in node.values())):
            raise ValueError("Each evidence node must use the flat evidence fields.")
    return Graph().parse(data=json.dumps(document), format="json-ld")


def read_pinned_inputs(graph):
    from rdflib import Literal, URIRef
    from rdflib.namespace import RDF as RDF_NS, XSD as XSD_NS

    collection = URIRef(COLLECTION)
    member_ids = {URIRef(entity(digest)) for digest in INPUTS.values()}
    if ((collection, RDF_NS.type, URIRef(PROV + "Collection")) not in graph
            or set(graph.objects(collection, URIRef(PROV + "hadMember"))) != member_ids):
        raise ValueError("The collection must contain exactly the pinned evidence members.")

    recovered = {}
    for name, digest in INPUTS.items():
        member = URIRef(entity(digest))
        source = graph.value(member, URIRef(DCT + "source"), any=False)
        declared_digest = graph.value(member, URIRef(DCT + "identifier"), any=False)
        payload = graph.value(member, RDF_NS.value, any=False)
        if source != URIRef(SOURCE + name) or declared_digest != Literal("sha256:" + digest):
            raise ValueError(f"The evidence source or identification changed: {name}")
        if not isinstance(payload, Literal) or payload.datatype != XSD_NS.base64Binary:
            raise ValueError(f"The evidence bytes are missing: {name}")
        data = payload.toPython()
        if not isinstance(data, bytes) or sha256(data) != digest:
            raise ValueError(f"The evidence bytes changed: {name}")
        recovered[name] = data
    return recovered


def replay_sources(data):
    reader_path = Path(__file__).with_name("compare.py")
    if sha256(reader_path.read_bytes()) != READER_SHA:
        raise ValueError("The local TCEP reader must match the pinned public version.")
    import compare as tcep

    rows = {}
    for transition in tcep.parse(data["change.json"]):
        base = tcep.parse(data[transition["base"]])
        roster = tcep.parse(data[transition["newRoster"]])
        historical, details = tcep.evaluate(base)
        outcome = tcep.change(base, roster)
        if not tcep.compare(outcome, transition["expect"]):
            raise ValueError(f"Replayed result differs from the published fixture: {transition['id']}")
        prior_team_size = None
        required_reviewers = None
        if details is not None:
            _, policy, original_roster = details
            prior_team_size = len(original_roster["members"])
            required_reviewers = policy["quorum"]
        rows[transition["id"]] = {
            "subject_digest": base["claim"]["subjectDigest"],
            "receiving_roster": transition["newRoster"],
            "historical_team_size": prior_team_size,
            "receiving_team_size": len(roster["members"]),
            "required_reviewers": required_reviewers,
            "historical_review": historical,
            "receiving_team_review": outcome,
        }
    return {
        "source_revision": REVISION,
        "reader_sha256": READER_SHA,
        "source_documents_recovered": len(data),
        "publisher_evidence_receipt_time": "outside_these_fixtures",
        "permission_to_act": "outside_this_test",
        "change_outcomes": dict(Counter(row["receiving_team_review"]["status"] for row in rows.values())),
        "transitions": rows,
    }


def replay(graph):
    return replay_sources(read_pinned_inputs(graph))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    commands.add_parser("export").add_argument("output", type=Path)
    convert = commands.add_parser("convert")
    convert.add_argument("bundle", type=Path)
    convert.add_argument("output", type=Path)
    commands.add_parser("replay").add_argument("bundle", type=Path)
    args = cli.parse_args()
    if args.command == "export":
        export_bundle(args.output)
    elif args.command == "convert":
        graph = read_prov(args.bundle)
        read_pinned_inputs(graph)
        write_new_file(args.output, graph.serialize(format="nt"))
    else:
        print(json.dumps(replay(read_prov(args.bundle)), indent=2))


if __name__ == "__main__":
    main()

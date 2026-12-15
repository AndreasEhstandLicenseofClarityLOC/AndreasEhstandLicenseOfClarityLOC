"""Read the public TCEP 0.1 fixtures from a local Git repository, offline.

python -B compare.py PATH_TO_TEAM_CHANGE_EVIDENCE
Python 3.11+, Git, pycryptodomex. Does not call the author's implementation.
For this fixed suite only. No production trust decisions, no real meeting data.
"""
import base64, hashlib, json, re, subprocess, sys
from collections import Counter
from datetime import datetime
from pathlib import Path
import Cryptodome
from Cryptodome.Signature import eddsa

REV = "218a2149a14ff9b32479dc30cf20eba77c0d147d"
ORIGIN = "https://github.com/zhaoxinghua09-cell/team-change-evidence"
FIELDS = {"subjectDigest":"SUBJECT_DIGEST_MISMATCH",
          "participantSetDigest":"PARTICIPANT_SET_MISMATCH",
          "configurationDigest":"CONFIGURATION_DIGEST_MISMATCH"}
NE = "NOT_EVALUABLE"

def require(ok, code):
    if not ok:
        raise ValueError(code)

def pairs(items):
    obj = dict(items)
    require(len(obj)==len(items), "DUPLICATE_MEMBER")
    return obj

def bad_number(_):
    raise ValueError("NUMBER")

def parse(raw):
    return json.loads(raw, object_pairs_hook=pairs, parse_float=bad_number, parse_constant=bad_number)

def encoded(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False,
                      separators=(",",":")).encode("utf-8")

def digest(obj):
    return "sha256:"+hashlib.sha256(encoded(obj)).hexdigest()

def select(items, value, code):
    for item in items:
        if digest(item)==value:
            return item
    raise ValueError(code)

def moment(t):
    require(isinstance(t,str) and re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)",t),"INVALID_TIMESTAMP")
    try:
        return datetime.fromisoformat(t)
    except ValueError:
        raise ValueError("INVALID_TIMESTAMP") from None

def binary(s, length):
    require(re.fullmatch(r"[a-zA-Z0-9_-]+",s),"BAD_ENCODING")
    b=base64.b64decode(s+'='*(-len(s)%4), altchars=b'-_',validate=True)
    require(len(b)==length and base64.urlsafe_b64encode(b).rstrip(b'=')==s.encode(),"BAD_ENCODING")
    return b

def snapshot(roster, keys):
    bad="INVALID_PARTICIPANT_SET"
    try:
        first,last=map(moment,(roster["validFrom"],roster["validUntil"]))
        require(first<last and roster["profile"]=="tcep.participant-set/0.1" and
                isinstance(roster["members"],list),bad)
        members,owners={},{}
        for member in roster["members"]:
            name=member["principal"]
            require(name and name not in members and member["kind"] in ("human","agent"),bad)
            require(all(isinstance(member[x],list) for x in ("keys","roles")),bad)
            members[name]=member
            for key in member["keys"]:
                if key in keys:
                    raw=binary(keys[key]["publicKey"],32)
                    require(owners.setdefault(raw,name)==name,bad)
        return members,first,last
    except (ValueError,TypeError,KeyError):
        raise ValueError(bad) from None

def qualification(members, name, key, role, later=False):
    require(name in members,"REVIEWER_REMOVED" if later else "REVIEWER_NOT_IN_PARTICIPANT_SET")
    member=members[name]
    require(key in member["keys"],"REVIEWER_KEY_NOT_BOUND")
    require(member["kind"]=="human","REVIEWER_NOT_HUMAN")
    require(role in member["roles"],"REVIEWER_LACKS_ROLE")

def receipt(env, keys, claim, cfg, snap):
    members,first,last=snap
    p,s=env["payload"],env["signature"]
    kid=s["keyId"]
    require(kid in keys,"UNTRUSTED_KEY")
    require(s["algorithm"]==keys[kid]["algorithm"]=="Ed25519","UNSUPPORTED_SIGNATURE_ALGORITHM")
    try:
        pub=eddsa.import_public_key(binary(keys[kid]["publicKey"],32))
    except ValueError:
        raise ValueError("INVALID_PUBLIC_KEY") from None
    try:
        eddsa.new(pub,"rfc8032").verify(b"tcep/0.1 review-receipt\n"+encoded(p), binary(s["value"],64))
    except ValueError:
        raise ValueError("INVALID_SIGNATURE") from None
    require(p["profile"]=="tcep.review-receipt/0.1" and p["receiptId"],"INVALID_RECEIPT")
    for field,code in FIELDS.items():
        require(p[field]==claim[field],code)
    qualification(members,p["reviewer"],kid,cfg["requiredRole"])
    require(first<=moment(p["reviewedAt"])<=last,"REVIEW_OUTSIDE_ROSTER_VALIDITY")
    require(p["action"]==cfg["requiredAction"],"ACTION_NOT_ACCEPTED")
    return p["reviewer"],kid

def check(case):
    require(case["profile"]=="tcep/0.1","PROFILE")
    c,e,k=case["claim"],case["evidence"],case["trustedKeys"]
    require(c["kind"]=="human_review","UNSUPPORTED_CLAIM")
    for field in FIELDS:
        label=re.sub(r"(?<!^)([A-Z])",r"_\1",field).upper()
        require(field in c,"MISSING_"+label)
        require(re.fullmatch("sha256:[0-9a-f]{64}",c[field]),"INVALID_"+label)
    cfg=select(e["configurations"],c["configurationDigest"],"UNKNOWN_CONFIGURATION")
    roster=select(e["participantSets"],c["participantSetDigest"],"UNKNOWN_PARTICIPANT_SET")
    require(cfg["profile"]=="tcep.review-configuration/0.1" and type(cfg["quorum"]) is int and
            cfg["quorum"]>=1 and cfg["requiredAction"]=="reviewed" and
            isinstance(cfg["requiredRole"],str) and cfg["requiredRole"],"INVALID_CONFIGURATION")
    snap=snapshot(roster,k)
    good=set()
    reasons=set()
    if not e["receipts"]:
        reasons.add("NO_REVIEW_RECEIPT")
        if e.get("meetingRecords"):
            reasons.add("MEETING_RECORD_ALONE")
    for env in e["receipts"]:
        try:
            good.add(receipt(env,k,c,cfg,snap))
        except ValueError as err:
            reasons.add(str(err))
    names=sorted({n for n,_ in good})
    ok=len(names)>=cfg["quorum"]
    if good and not ok:
        reasons.add("QUORUM_NOT_MET")
    return {"verdict":"ESTABLISHED" if ok else NE,"reviewers":names,
            "reasons":[] if ok else sorted(reasons)},(good,cfg,roster)

def evaluate(case):
    try:
        return check(case)
    except ValueError as err:
        return {"verdict":NE,"reasons":[str(err)],"reviewers":[]},None
    except (KeyError,TypeError,AttributeError):
        return {"verdict":NE,"reasons":["INVALID_CASE"],"reviewers":[]},None

def change(case,new):
    result,details=evaluate(case)
    if result["verdict"]==NE:
        return {"status":NE,"reasons":["BASIS_NOT_ESTABLISHED"]}
    good,cfg,old=details
    try:
        members,_,_=snapshot(new,case["trustedKeys"])
    except ValueError:
        return {"status":NE,"reasons":["INVALID_NEW_PARTICIPANT_SET"]}
    if new["team"]!=old["team"]:
        return {"status":NE,"reasons":["DIFFERENT_TEAM"]}
    still=set()
    lost={}
    for name,kid in sorted(good):
        try:
            qualification(members,name,kid,cfg["requiredRole"],True)
            still.add(name)
        except ValueError as err:
            lost[name]=str(err)
    status="CARRY_FORWARD" if len(still)>=cfg["quorum"] else "REVIEW_REQUIRED"
    if digest(old)==digest(new):
        status="UNCHANGED"
    return {"status":status,"still":sorted(still),"lostReason":sorted({v for n,v in lost.items() if n not in still})}

def compare(got,wanted):
    return all(set(values)<=set(got.get("reasons",[])) if k=="reasons_incl"
               else k in got and got[k]==values for k,values in wanted.items())

def run(repo):
    def git(*args):
        return subprocess.check_output(["git","-C",str(repo),*args])
    def read(name):
        require(bool(re.fullmatch(r"[a-zA-Z0-9_/-]+\.json",name)),"CASE_PATH")
        return parse(git("cat-file","blob",REV+":cases/"+name))
    names=[s.removeprefix("cases/") for s in git("ls-tree","-r","--name-only",REV,
           "cases/valid","cases/invalid").decode().splitlines() if s.endswith(".json")]
    cases={s:read(s) for s in names}
    observed={s:evaluate(case)[0] for s,case in cases.items()}
    tasks=read("change.json")
    changed={t["id"]:change(cases[t["base"]],read(t["newRoster"])) for t in tasks}
    wanted=read("expected.json")
    require(set(wanted)==set(observed) and len(observed)==35 and len(tasks)==len(changed)==7,"COVERAGE")
    def row(r,w):
        return {"actual":r,"expected":w,"match":compare(r,w)}
    runs={n:row(v,wanted[n]) for n,v in observed.items()}
    switches={t["id"]:row(changed[t["id"]],t["expect"]) for t in tasks}
    a,b=[cases[n] for n in ("invalid/01-meeting-record-alone.json","valid/06-meeting-record-plus-receipt.json")]
    diffs=[n for n in a if n!="evidence" and a[n]!=b[n]]+["evidence."+n for n in a["evidence"] if a["evidence"][n]!=b["evidence"][n]]
    positive=[cases[n]["evidence"] for n,v in observed.items() if v["verdict"]=="ESTABLISHED"]
    return {"source":ORIGIN+"/tree/"+REV,"script_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "python":sys.version.split()[0],"pycryptodomex":Cryptodome.__version__,
            "cases_matching":sum(r["match"] for r in runs.values()),"changes_matching":sum(r["match"] for r in switches.values()),
            "cases":dict(Counter(v["verdict"] for v in observed.values())),
            "changes":dict(Counter(v["status"] for v in changed.values())),
            "pair_differences":sorted(diffs),
            "positive_case_receipt_fields":sorted({k for e in positive for r in e["receipts"] for k in r["payload"]}),
            "positive_case_decisions":dict(Counter(r["payload"]["decision"] for e in positive for r in e["receipts"])),
            "checks":runs,"reassessments":switches}

if __name__=="__main__":
    report=run(Path(sys.argv[1]))
    print(json.dumps(report,indent=2,sort_keys=True))
    sys.exit(0 if report["cases_matching"]==35 and report["changes_matching"]==7 else 1)


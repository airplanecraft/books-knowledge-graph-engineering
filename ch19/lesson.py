"""Check an independently submitted supply investigation.
Book: Chapter 19, section 19.1
Run: python lab.py run 19.1 --run supply
"""
import hashlib
import json
import tempfile
from ch19.routes import graph, inspect, projection
from pathlib import Path
DATA = Path(__file__).parent / "data"
def read(path):
    return json.loads(path.read_text())
def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")

def check(condition, message):
    if not condition:
        raise ValueError(message)

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def run(part, folder, driver):
    sub = folder / "submission"
    rows = read(DATA / "receipts.json")
    rules = read(DATA / "policy.json")
    scope = folder.name
    with driver.session(database="neo4j") as session:
        if part == 1:
            baseline = read(sub / "baseline.json")
            check(sorted(baseline["rows"]) == sorted(rows), "Source occurrence or endpoint differs")
            check(baseline["conflict"] == ["N7","D1","unconfirmed"], "Review the reopening report")
            graph(session, scope, baseline["rows"])
            stored, _ = inspect(session, scope)
            check(stored == sorted(rows), "Graph round trip differs")
            print("Baseline reconciled. Source occurrences", len(stored))
        elif part == 2:
            result = read(sub / "findings.json")
            stored, paths = inspect(session, scope)
            approvals = sorted(r[0] for r in stored if r[4] == "approved")
            check(result == {"paths":paths,"orders":sorted({p[-1] for p in paths}),
                             "qualification":approvals}, "Reconcile paths, orders and qualifications")
            print("Evidence paths",len(paths),"unique orders",len(result["orders"]),"approvals",len(approvals))
        elif part == 3:
            answer = read(sub / "answer.json")
            _, paths = inspect(session, scope)
            check(answer["status"] == "potential exposure" and answer["pending"] == rules["pending"], "Check promise and missing facts")
            check(answer["claims"] == [[p[-1],p[:3]] for p in paths], "Cite each complete path")
            check(answer["qualification"] == ["V","Amber","Q1"], "Check approval citation")
            print("Cited exposure clauses",len(paths),"unresolved conditions",len(answer["pending"]))
        else:
            package = sub / "handoff"
            names = ["backup.json","policy.json","envelope.json","acceptance.json"]
            manifest = read(package/"manifest.json")
            check(manifest == {name:digest(package/name) for name in names}, "Package digest mismatch")
            baseline = read(package/"backup.json")
            check(sorted(baseline) == sorted(rows), "Backup differs from accepted receipts")
            check(read(package/"policy.json") == rules, "External rule version mismatch")
            envelope = read(package/"envelope.json")
            check(envelope == read(DATA/"envelope.json"), "Correction differs")
            with tempfile.TemporaryDirectory(dir=folder) as target:
                destination = Path(target)
                for name in names:
                    (destination/name).write_bytes((package/name).read_bytes())
                restored = read(destination/"backup.json")
                scope = destination.name
                before = projection(session,scope,restored,{"D1"})
                cache = {("buyer","r1","p1"):before}
                channels = ("sql","lookup","alias","keyword","vector")
                check(all("B4" in before[ch] for ch in channels), "Missing positive control")
                corrected = restored
                for replay in range(2):
                    corrected = [r for r in corrected if r[0] != envelope["withdraw"]]
                    graph(session,scope,corrected)
                    _, after = inspect(session,scope)
                    view = projection(session,scope,corrected,{"D1",envelope["buyer_revoke"]})
                    check(("buyer","r2","p2") not in cache or cache["buyer","r2","p2"] == view, "Replay changed view")
                    for channel in channels:
                        check("B4" not in view[channel], "Hidden edge in "+channel)
                    check(not any(view[k] for k in ("paths","orders","citations")), "Hidden path survived")
                    cache["buyer","r2","p2"] = view
                expected = {"owner":rules["owner"],"before":before["paths"],"corrected":after,
                            "buyer":view["orders"],"old_cache_usable":False}
                check(read(destination/"acceptance.json") == expected, "Reconcile the signed acceptance rows")
                graph(session,scope,[])
                print("Restored paths",len(before["paths"]),"corrected",len(after),"buyer orders",len(view["orders"]))
                print("Repeated projection agrees. Historical buyer cache excluded.")
